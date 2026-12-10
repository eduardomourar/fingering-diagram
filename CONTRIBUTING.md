# Contributing

## Fingering diagrams

To help build the proper fingering diagrams, you should consider:

1. Spreadsheet contaning most of current diagrams [here](./fingering.ods)
2. Use the online Fiati fingering diagram builder (all credits to [Angus Moncrieff](https://github.com/gusmoney)): https://fiati-fingerings-builder.netlify.app/

## Tests

The end-to-end tests run the plugin in a real, headless MuseScore inside Docker and check the
result: the diagrams for [sample.mscx](./sample.mscx) match the reference made with MuseScore 3,
the warning messages appear when they should, a run that fails halfway leaves the score unchanged,
and every diagram is drawn in an SVG export. CI runs both on every pull request.

```sh
docker compose -f tests/e2e/compose.yaml run --rm --build e2e             # MuseScore 3.6.2 (x86_64; emulated on ARM hosts, slower)
docker compose -f tests/e2e/compose.yaml run --rm --build e2e-musescore4  # MuseScore Studio 4.7.8
```

## Writing for MuseScore 3 and 4

One `fingeringdiagram.qml` serves both versions:

* Imports are limited to modules that exist in both Qt 5 (MuseScore 3) and Qt 6 (MuseScore 4.4+);
  `QtQuick.Dialogs` is not one of them, so messages use a plain `Window`.
* MuseScore 4.4+ reads `title`, `description`, `version`, `categoryCode` and `thumbnailName`
  from the top of the file as text before running it. Keep them on single lines in double quotes;
  4.x-only properties are written as `//4.4 name: "value"` so MuseScore 3 ignores them.
* Since MuseScore 4.6, `Part.instrumentId` is MuseScore's own id (e.g. `flute`); the MusicXML id
  the fingering tables use (e.g. `wind.flutes.flute`) is `Part.musicXmlId`.
* Score changes are wrapped in `curScore.startCmd()` / `curScore.endCmd()`.
