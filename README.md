# Fingering Diagram plugin for MuseScore 3.x and 4.x

Fingering Diagram Plugin for MuseScore is a tool to create scores with instrument fingering diagrams.
It works with MuseScore 3.2.1 and newer, including MuseScore Studio 4.x.

## Introduction
This is a plugin that automatically adds fingering diagram/chart for different musical instruments (initially for windwood) to the score. Note that if the staff instrument is not wind (`wind.*`) or brass (`brass.*`) then no fingering will be applied. Those are the instruments currently supported:

* Flute (wind.flutes.flute)
* Piccolo (wind.flutes.flute.piccolo)
* Soprano and Alto Recorder (wind.flutes.recorder)
* Saxophone (wind.reed.saxophone)
* Low and Tin Whistles (wind.flutes.whistle)
* Xaphoon (wind.reed.xaphoon)
* Tuba (brass.tuba)
* Clarinet (wind.reed.clarinet)

## Installation

### 1. Install the Fiati font

This plugin draws the diagrams with the **Fiati** font. Download the latest release from
https://github.com/eduardomourar/fiati/releases and install the font file in the format you prefer.

* **MuseScore 3.7 and 4.x need a Fiati release newer than v0.301.** Fiati v0.301 and older only
  display in MuseScore 3.6 and older; newer MuseScore versions add the diagrams but show them
  blank (see [Font](#font)). Remove any older Fiati font before installing the new one.
* On Windows, right-click the font file and choose **Install for all users**, or
  MuseScore (and thus this plugin) won't have access to it.
* Restart MuseScore after installing the font.

### 2. Install the plugin

* Download the latest release zip (or the [repository](https://github.com/eduardomourar/fingering-diagram/archive/main.zip)) and unzip it.
  The font is not included; install it separately as described above.
* Copy the `fingeringdiagram` folder (or `fingeringdiagram.qml` and `fingeringdiagram.png`) to your MuseScore plugins folder:
  * **MuseScore 4:** `Documents/MuseScore4/Plugins` — see the [MuseScore 4 handbook](https://handbook.musescore.org/customization/plugins).
  * **MuseScore 3:** `Documents/MuseScore3/Plugins` — see the [MuseScore 3 handbook](https://musescore.org/en/handbook/3/plugins#installation).
* Enable the plugin:
  * **MuseScore 4:** open **Plugins → Manage plugins**, click **Fingering Diagram** and choose **Enable**.
  * **MuseScore 3:** open **Plugins → Plugin Manager**, tick **fingeringdiagram** and click **OK**.

### 3. Use it

Select the notes (or nothing, for the whole score) and run **Plugins → Fingering Diagram**
(in MuseScore 4 it is listed under **Composing/arranging tools**).
The diagrams are added as fingering elements and can be undone with Ctrl+Z / Cmd+Z.

## Font

Fiati v0.301 and older build each diagram by stacking glyphs that all have an advance width of 0.
MuseScore 3.7 and 4.x skip zero-width glyphs, so with those versions of the font the diagrams are blank.

When the plugin detects such a font on MuseScore 3.7 or newer, it still adds the diagrams
and then explains how to replace the font. Once the new font is installed and MuseScore is
restarted, the diagrams already in the score appear.

## Known issues

Sometimes the diagrams are placed too close together. In order to improve readability, you can either make the font smaller, or set the [minimum note distance](https://musescore.org/en/handbook/3/measure#options) to 1.5sp or higher. 

## Preview

Image exported from the [sample MuseScore file](./sample.mscx) included in this project.

<img src="screenshot.svg" alt="Screenshot" width="700">

## Contributing

See [CONTRIBUTING.md](./CONTRIBUTING.md) for how the fingering diagrams are built, how to run the
tests, and notes on supporting MuseScore 3 and 4 in the same plugin.

## IMPORTANT
NO WARRANTY
THE PROGRAM IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND, EITHER EXPRESSED OR IMPLIED, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE. THE ENTIRE RISK AS TO THE QUALITY AND PERFORMANCE OF THE PROGRAM IS WITH YOU. SHOULD THE PROGRAM PROVE DEFECTIVE, YOU ASSUME THE COST OF ALL NECESSARY SERVICING, REPAIR OR CORRECTION.

IN NO EVENT UNLESS REQUIRED BY APPLICABLE LAW THE AUTHOR WILL BE LIABLE TO YOU FOR DAMAGES, INCLUDING ANY GENERAL, SPECIAL, INCIDENTAL OR CONSEQUENTIAL DAMAGES ARISING OUT OF THE USE OR INABILITY TO USE THE PROGRAM (INCLUDING BUT NOT LIMITED TO LOSS OF DATA OR DATA BEING RENDERED INACCURATE OR LOSSES SUSTAINED BY YOU OR THIRD PARTIES OR A FAILURE OF THE PROGRAM TO OPERATE WITH ANY OTHER PROGRAMS), EVEN IF THE AUTHOR HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH DAMAGES.
