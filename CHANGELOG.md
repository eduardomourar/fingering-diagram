# Changelog

## [1.8.0](https://github.com/eduardomourar/fingering-diagram/compare/v1.7.3...v1.8.0) (2026-12-11)


### Features

* add plugin manager title, category and thumbnail for MuseScore 4 ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))
* package the plugin folder with thumbnail and font in the release zip ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))
* ship a patched Fiati font that displays in MuseScore 3.7 and 4.x ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))
* support MuseScore 4 ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))
* warn when the original Fiati font is detected on MuseScore 3.7 or newer ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))


### Bug Fixes

* fall back to the MIDI program when a part has no instrument id ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))
* give G, B♭ and D xaphoons their own fingerings in MuseScore 4 ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))
* make the plugin's score changes a single undo step in MuseScore 4 ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))
* match staves to the right instrument when a part has more than one staff ([cd8cf92](https://github.com/eduardomourar/fingering-diagram/commit/cd8cf9255abe9f6f8f790f4a62566f8113afb198))

## [1.7.3](https://github.com/eduardomourar/fingering-diagram/compare/v1.7.2...v1.7.3) (2023-04-01)


### Bug Fixes

* update copyright year to 2023 ([#33](https://github.com/eduardomourar/fingering-diagram/issues/33)) ([027a287](https://github.com/eduardomourar/fingering-diagram/commit/027a287cab70822c9940b7190b3060d7331a7914))

## [1.7.2](https://github.com/eduardomourar/fingering-diagram/compare/v1.7.1...v1.7.2) (2022-09-11)


### Bug Fixes

* minor formatting issue ([#30](https://github.com/eduardomourar/fingering-diagram/issues/30)) ([e3e8da9](https://github.com/eduardomourar/fingering-diagram/commit/e3e8da94b6f6903d5824723c1fb5454bda1026c9))

## [1.7.1](https://github.com/eduardomourar/fingering-diagram/compare/v1.7.0...v1.7.1) (2022-09-11)


### Bug Fixes

* support older version of qt quick ([#28](https://github.com/eduardomourar/fingering-diagram/issues/28)) ([3430cc1](https://github.com/eduardomourar/fingering-diagram/commit/3430cc1db87d8c5f93ed1902c9dfcc23065b024f))

## [1.7.0](https://github.com/eduardomourar/fingering-diagram/compare/v1.6.0...v1.7.0) (2022-09-10)


### Features

* use fingering element by default ([#25](https://github.com/eduardomourar/fingering-diagram/issues/25)) ([9f4a44f](https://github.com/eduardomourar/fingering-diagram/commit/9f4a44f600d43cee7be13dcc2d487f22c12c2623))

## [1.6.0](https://github.com/eduardomourar/fingering-diagram/compare/v1.5.0...v1.6.0) (2021-04-25)


### Bug Fixes

* Fix for "Method names cannot begin with an upper case letter" ([#23](https://github.com/eduardomourar/fingering-diagram/issues/23)) - Thanks to @nucklearproject

## [1.5.0](https://github.com/eduardomourar/fingering-diagram/compare/v1.4.0...v1.5.0) (2020-11-25)


### Features

* Support for Tuba fingering ([#22](https://github.com/eduardomourar/fingering-diagram/issues/22)) - Thanks to @schuellerf
* Support for Clarinet fingering ([#2](https://github.com/eduardomourar/fingering-diagram/issues/2)) - Thanks to @gusmoney

## [1.4.0](https://github.com/eduardomourar/fingering-diagram/compare/v1.3.0...v1.4.0) (2020-09-16)


### Bug Fixes

* Fix Tenor and Baritone Saxophone transposition ([#19](https://github.com/eduardomourar/fingering-diagram/issues/19)) - Thanks to @gusmoney

## [1.3.0](https://github.com/eduardomourar/fingering-diagram/compare/v1.2.0...v1.3.0) (2020-06-27)


### Features

* Support for Alto Recorder ([#17](https://github.com/eduardomourar/fingering-diagram/issues/17)) - Thanks to @eduardobaitello

## [1.2.0](https://github.com/eduardomourar/fingering-diagram/compare/v1.1.0...v1.2.0) (2020-02-06)


### Features

* Support for Saxophone diagrams ([#5](https://github.com/eduardomourar/fingering-diagram/issues/5)) - Thanks to @Khrisbie

## [1.1.0](https://github.com/eduardomourar/fingering-diagram/compare/v1.0.0...v1.1.0) (2020-01-21)


### Features

* Support for Low and Tin Whistles diagrams ([#9](https://github.com/eduardomourar/fingering-diagram/issues/9)) - Thanks to @jgadsden
* Support for Xaphoon diagrams ([#10](https://github.com/eduardomourar/fingering-diagram/issues/10)) - Thanks to @skuntzmann

## [1.0.0](https://github.com/eduardomourar/fingering-diagram/tree/v1.0.0) (2020-01-06)


### Features

* Use the Fiati music font
* Add Flute, Piccolo, Recorder diagram
* Generic fingering that can be used for clarinet, oboe, bassoon, saxophone, etc
