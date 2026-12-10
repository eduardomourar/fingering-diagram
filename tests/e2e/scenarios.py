"""End-to-end scenarios for the Fingering Diagram plugin.

They run inside the tests/e2e Docker image against a headless MuseScore 3.
MuseScore loads a score, runs the plugin (`-p`) and saves the result, which is checked here.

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

APP = "/opt/ms/AppRun"
FONT = "/usr/local/share/fonts/fiati-regular.otf"
TIMEOUT = 600
MESSAGE_MARK = "FDTEST-MESSAGE:"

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


def instrumented_plugin(src, dst):
    """Write a copy of the plugin that logs the title of every message dialog it opens."""
    with open(src, encoding="utf-8") as f:
        code = f.read()
    code, count = re.subn(
        r"(\w+)\.open\(\);",
        lambda m: f"console.error('{MESSAGE_MARK}' + {m.group(1)}.title); {m.group(0)}",
        code,
    )
    assert count > 0, "no dialog open() calls found"
    with open(dst, "w", encoding="utf-8") as f:
        f.write(code)


def mscore(args):
    """Run MuseScore headless; return (exit code, combined console output)."""
    proc = subprocess.run(
        ["xvfb-run", "-a", APP] + args,
        capture_output=True,
        text=True,
        check=False,
        errors="replace",
        timeout=TIMEOUT,
    )
    return proc.returncode, proc.stdout + proc.stderr


def run_plugin(plugin_path, score, name):
    """Run the plugin on a copy of `score`."""
    workdir = f"/tmp/e2e/{name}"
    shutil.rmtree(workdir, ignore_errors=True)
    os.makedirs(workdir)
    shutil.copy(score, f"{workdir}/in.mscx")
    out = f"{workdir}/out.mscx"
    code, output = mscore(["-p", plugin_path, "-o", out, f"{workdir}/in.mscx"])
    messages = re.findall(re.escape(MESSAGE_MARK) + r"(.*)", output)
    qml_errors = [
        line
        for line in output.splitlines()
        if re.search(r"\.qml:\d+|ReferenceError|TypeError", line)
    ]
    return code, out, messages, qml_errors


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
    code, out, messages, errors = run_plugin(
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
    code, out, messages, errors = run_plugin(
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
        code, out, messages, errors = run_plugin(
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
    plugin = "/tmp/e2e/fingeringdiagram.qml"
    instrumented_plugin(f"{src}/fingeringdiagram.qml", plugin)

    output = scenario_sample(plugin, sample, fixtures)
    scenario_unsupported(plugin, fixtures)
    scenario_font_missing(plugin, fixtures)
    if output:
        scenario_render(output)

    print(
        f"\n{'FAILED: ' + ', '.join(failures) if failures else 'ALL SCENARIOS PASSED'}"
    )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
