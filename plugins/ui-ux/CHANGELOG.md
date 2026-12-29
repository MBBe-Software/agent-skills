# Changelog

## 1.2.0

- New `ui-ux-interview`: goes through known problems with the user, records their decisions and applies the chosen fixes.
- New `ui-ux-prototyper`: builds any number of structurally different, near-production HTML options. `prototypes.py` checks them in source and, where Chrome, Chromium or Edge is installed, in the browser at desktop and phone size, and writes a comparison page.
- Findings accept a `decision` (`fix`, `later` or `keep`). Postponed and kept findings no longer hold up the final approval.

## 1.1.0

- `ui-ux-controller` is now `ui-ux-designer`.
- Quick reviews and small changes are handled in the conversation, without a profile or audit folder.
- A target can be covered by code, a capture or a written observation, so live sites and designs can be audited without source access. `source` and `cause` are optional.
- Captures can be PNG, JPEG, WebP, GIF, AVIF, HEIC, MP4, MOV or WebM, and live in `captures/` instead of `screenshots/`.
- Findings can link to any issue tracker. Reading issue state remains GitHub only.
- A resolution's `sha` is now `revision` and accepts any version name. Findings marked `"visual": false` need no `after` capture.
- Removed scoring.
- Token and translation rules apply only to projects that have them. Added a web target size and guidance for mobile, desktop and other surfaces. Visual preferences are suggestions, not review rules.
- The README is in English.

## 1.0.0

First release.

- `ui-ux-auditor` reviews and `ui-ux-controller` designs and fixes. Both read the project's own rules from `ui-ux-audits/PROJECT.md` and `config.json`; the skills contain none.
- The review criteria and repair policy exist once and are shared.
- `audit_ui.py` takes severities, areas, labels and the issue repository from the project config, works without an issue tracker, and accepts uncommitted fixes. `--setup` creates the project files.
- Interface text is checked in every language the product ships.
