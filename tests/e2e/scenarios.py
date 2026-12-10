"""End-to-end scenarios for the Fingering Diagram plugin.

They run inside the tests/e2e Docker images against a headless MuseScore:
MuseScore 3 (tests/e2e/Dockerfile) runs the plugin with `-p`, MuseScore 4
(tests/e2e/Dockerfile.musescore4, MUSESCORE=4) through its converter with
`--extension`. Both load a score, run the plugin and save the result, which is
checked here.

Usage (inside the container): python3 scenarios.py <src-dir>
where <src-dir> holds fingeringdiagram.qml and sample.mscx.
"""

import glob
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

MUSESCORE = os.environ.get("MUSESCORE", "3")
APP = "/opt/ms/AppRun"
FONT = "/usr/local/share/fonts/fiati-regular.otf"
# The original Fiati v0.301 font, whose zero-width glyphs MuseScore 3.7+ does not draw.
# The MuseScore 3 image installs it as FONT; the MuseScore 4 image keeps a copy here.
ORIGINAL_FONT = "/opt/fiati-original.otf"
MS4_PLUGIN = os.path.expanduser(
    "~/Documents/MuseScore4/Plugins/fingeringdiagram/fingeringdiagram.qml"
)
MS4_URI = "musescore://extensions/v1/fingeringdiagram/fingeringdiagram.qml"
MS4_LOG_DIR = os.path.expanduser("~/.local/share/MuseScore/MuseScore4/logs")
TIMEOUT = 600
MESSAGE_MARK = "FDTEST-MESSAGE:"
ROLLBACK_MARK = "FDTEST-ROLLBACK"

failures = []


def fingerings(path):
    """Per staff id: list of (pitch, fingering text) in score order."""
    root = ET.parse(path).getroot()
    result = {}
    for staff in root.iter("Staff"):
        if staff.get("id") is None or staff.find("Measure") is None:
            continue
        seq = []
        for note in staff.iter("Note"):
            for fingering in note.findall("Fingering"):
                text = fingering.find("text")
                seq.append(
                    (
                        note.findtext("pitch"),
                        "".join(text.itertext()) if text is not None else None,
                    )
                )
        result[staff.get("id")] = seq
    return result


def count_fingerings(path):
    return sum(len(seq) for seq in fingerings(path).values())


def inject(code, anchor, addition):
    """Insert `addition` right after the single occurrence of `anchor`."""
    assert code.count(anchor) == 1, f"injection point not found: {anchor!r}"
    return code.replace(anchor, anchor + addition)


def instrumented_plugin(src, dst, fail_on_second_staff=False):
    """Write a copy of the plugin that logs the title of every message window it
    opens. console.error is the only console level MuseScore 4 writes to its log.
    With fail_on_second_staff, rendering throws after the first staff got its
    fingerings, to check that the half-applied command is rolled back."""
    with open(src, encoding="utf-8") as f:
        code = f.read()
    code = inject(
        code,
        "\t\tmessageWindow.show();\n",
        f"\t\tconsole.error('{MESSAGE_MARK}' + messageWindow.title);\n",
    )
    if fail_on_second_staff:
        code = inject(
            code,
            "\t\t\t\tstaffChanged += 1;\n",
            f"\t\t\t\tif (staffChanged == 2) {{ console.error('{ROLLBACK_MARK}'); "
            f"throw new Error('{ROLLBACK_MARK}'); }}\n",
        )
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(code)


def mscore(args):
    """Run MuseScore headless; return (exit code, combined console and log output)."""
    for log in glob.glob(os.path.join(MS4_LOG_DIR, "*.log")):
        os.remove(log)
    proc = subprocess.run(
        ["xvfb-run", "-a", APP] + args,
        capture_output=True,
        text=True,
        check=False,
        errors="replace",
        timeout=TIMEOUT,
    )
    output = proc.stdout + proc.stderr
    for log in glob.glob(os.path.join(MS4_LOG_DIR, "*.log")):
        with open(log, encoding="utf-8", errors="replace") as f:
            output += f.read()
    return proc.returncode, output


def run_plugin(plugin_path, score, name):
    """Run the plugin on a copy of `score`. MuseScore 4 treats the folder of an
    .mscx output as its project folder, so the output gets a folder of its own."""
    workdir = f"/tmp/e2e/{name}"
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(f"{workdir}/out")
    shutil.copy(score, f"{workdir}/in.mscx")
    out = f"{workdir}/out/out.mscx"
    if MUSESCORE == "4":
        code, output = mscore(["-o", out, f"{workdir}/in.mscx", "--extension", MS4_URI])
    else:
        code, output = mscore(["-p", plugin_path, "-o", out, f"{workdir}/in.mscx"])
    messages = re.findall(re.escape(MESSAGE_MARK) + r"(.*)", output)
    qml_errors = [
        line
        for line in output.splitlines()
        if re.search(
            r"\.qml:\d+|ReferenceError|TypeError|ExtPluginRunner.*(Failed|error)", line
        )
    ]
    return code, out, messages, qml_errors, output


def set_font(path):
    if path:
        shutil.copy(path, FONT)
    elif os.path.exists(FONT):
        os.remove(FONT)
    subprocess.run(["fc-cache", "-f"], check=True)


def check(name, condition, detail=""):
    print(
        f"  {'PASS' if condition else 'FAIL'}: {name}{' - ' + detail if detail else ''}"
    )
    if not condition:
        failures.append(name)


def strip_fingerings(src, dst, transform=None):
    with open(src, encoding="utf-8") as f:
        text = re.sub(r"\s*<Fingering>.*?</Fingering>", "", f.read(), flags=re.DOTALL)
    if transform:
        text = transform(text)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)


def scenario_sample(plugin, sample, fixtures):
    print("Sample score: diagrams match the reference")
    code, out, messages, errors, _ = run_plugin(
        plugin, f"{fixtures}/sample-clean.mscx", "sample"
    )
    check("MuseScore exits 0", code == 0, f"exit {code}")
    check("no QML/plugin errors", not errors, "; ".join(errors[:3]))
    check("no message dialog", not messages, ", ".join(messages))
    if not os.path.exists(out):
        check("output written", False)
        return None
    expected, actual = fingerings(sample), fingerings(out)
    for staff in sorted(expected, key=int):
        check(
            f"staff {staff} fingerings match reference",
            expected[staff] == actual.get(staff),
            f"expected {len(expected[staff])}, got {len(actual.get(staff, []))}",
        )
    return out


def scenario_unsupported(plugin, fixtures):
    print("Score without supported instruments: nothing changes, message shown")
    code, out, messages, errors, _ = run_plugin(
        plugin, f"{fixtures}/piano.mscx", "unsupported"
    )
    check("MuseScore exits 0", code == 0, f"exit {code}")
    check("no QML/plugin errors", not errors, "; ".join(errors[:3]))
    check(
        '"No valid score found" shown',
        messages == ["No valid score found"],
        str(messages),
    )
    check("no fingerings added", count_fingerings(out) == 0)


def scenario_font_missing(plugin, fixtures):
    print("Fiati font missing: nothing changes, message shown")
    set_font(None)
    try:
        code, out, messages, errors, _ = run_plugin(
            plugin, f"{fixtures}/sample-clean.mscx", "font-missing"
        )
    finally:
        set_font(f"{fixtures}/fiati.otf")
    check("MuseScore exits 0", code == 0, f"exit {code}")
    check("no QML/plugin errors", not errors, "; ".join(errors[:3]))
    check(
        '"Missing Fiati music font!" shown',
        messages == ["Missing Fiati music font!"],
        str(messages),
    )
    check("no fingerings added", count_fingerings(out) == 0)


def scenario_outdated_font(plugin, fixtures):
    expect_warning = MUSESCORE == "4"
    print(
        "Original (zero-width) Fiati font: diagrams added, "
        + ("outdated-font warning shown" if expect_warning else "no warning before 3.7")
    )
    original = (
        ORIGINAL_FONT if os.path.exists(ORIGINAL_FONT) else f"{fixtures}/fiati.otf"
    )
    set_font(original)
    try:
        code, out, messages, errors, _ = run_plugin(
            plugin, f"{fixtures}/sample-clean.mscx", "font-outdated"
        )
    finally:
        set_font(f"{fixtures}/fiati.otf")
    check("MuseScore exits 0", code == 0, f"exit {code}")
    check("no QML/plugin errors", not errors, "; ".join(errors[:3]))
    expected = ["Outdated Fiati music font"] if expect_warning else []
    check("expected messages", messages == expected, str(messages))
    check(
        "all 380 fingerings added",
        count_fingerings(out) == 380,
        str(count_fingerings(out)),
    )


def scenario_rollback(src, plugin, fixtures):
    print("Rendering fails halfway: the score is left unchanged")
    instrumented_plugin(src, plugin, fail_on_second_staff=True)
    try:
        code, out, _, _, output = run_plugin(
            plugin, f"{fixtures}/sample-clean.mscx", "rollback"
        )
    finally:
        instrumented_plugin(src, plugin)
    check("MuseScore exits 0", code == 0, f"exit {code}")
    check("rendering failed on the second staff", ROLLBACK_MARK in output)
    check(
        "no fingerings left in the score",
        os.path.exists(out) and count_fingerings(out) == 0,
        str(count_fingerings(out)) if os.path.exists(out) else "no output",
    )


def scenario_g_xaphoon(plugin, fixtures, ms4_output):
    print("G xaphoon (MuseScore 4 id g-xaphoon): diagrams transposed by 5 semitones")
    xaphoon = "8"

    def to_g(text):
        assert '<Instrument id="xaphoon">' in text
        return text.replace('<Instrument id="xaphoon">', '<Instrument id="g-xaphoon">')

    strip_fingerings(ms4_output, f"{fixtures}/g-xaphoon.mscx", to_g)
    _, out, _, errors, _ = run_plugin(plugin, f"{fixtures}/g-xaphoon.mscx", "g-xaphoon")
    check("no QML/plugin errors", not errors, "; ".join(errors[:3]))
    c_fingering = dict(fingerings(ms4_output)[xaphoon])
    g_result = fingerings(out)[xaphoon]
    compared = [
        (text, c_fingering[str(int(pitch) + 5)])
        for pitch, text in g_result
        if str(int(pitch) + 5) in c_fingering
    ]
    check(
        "G xaphoon fingering(p) == C xaphoon fingering(p + 5)",
        len(compared) > 5 and all(got == want for got, want in compared),
        f"{sum(got == want for got, want in compared)}/{len(compared)} equal",
    )


def scenario_render(score_with_fingerings):
    print("Every diagram is drawn in the SVG export")
    workdir = "/tmp/e2e/render"
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(workdir)
    code, _ = mscore(["-o", f"{workdir}/page.svg", score_with_fingerings])
    drawn = 0
    for svg in glob.glob(f"{workdir}/*.svg"):
        with open(svg, encoding="utf-8") as f:
            drawn += f.read().count('class="Fingering"')
    expected = count_fingerings(score_with_fingerings)
    check("SVG export exits 0", code == 0, f"exit {code}")
    check(
        "all fingerings drawn",
        drawn == expected and expected > 0,
        f"{drawn} of {expected}",
    )


def main(src):
    fixtures = "/tmp/e2e/fixtures"
    os.makedirs(fixtures, exist_ok=True)
    shutil.copy(FONT, f"{fixtures}/fiati.otf")
    sample = f"{src}/sample.mscx"
    strip_fingerings(sample, f"{fixtures}/sample-clean.mscx")

    def to_piano(text):
        text = re.sub(
            r"<instrumentId>[^<]*</instrumentId>",
            "<instrumentId>keyboard.piano</instrumentId>",
            text,
        )
        return re.sub(r'<program value="\d+"/>', '<program value="0"/>', text)

    strip_fingerings(sample, f"{fixtures}/piano.mscx", to_piano)
    plugin = MS4_PLUGIN if MUSESCORE == "4" else "/tmp/e2e/fingeringdiagram.qml"
    instrumented_plugin(f"{src}/fingeringdiagram.qml", plugin)

    print(f"== MuseScore {MUSESCORE}")
    output = scenario_sample(plugin, sample, fixtures)
    scenario_unsupported(plugin, fixtures)
    scenario_font_missing(plugin, fixtures)
    scenario_outdated_font(plugin, fixtures)
    scenario_rollback(f"{src}/fingeringdiagram.qml", plugin, fixtures)
    if output:
        if MUSESCORE == "4":
            scenario_g_xaphoon(plugin, fixtures, output)
        scenario_render(output)

    print(
        f"\n{'FAILED: ' + ', '.join(failures) if failures else 'ALL SCENARIOS PASSED'}"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
