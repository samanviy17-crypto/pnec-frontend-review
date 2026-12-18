# Attribution

Original repository licenses are preserved verbatim in LICENSE. This snapshot
packages work from whitelunarium/Beasts_FrontEnd and whitelunarium/Beasts_Flask,
with PNEC capstone contributions from samanviy17-crypto/team-portfolio.
The original frontend README credits Ethan Patel, Aneesh Deevi and Samarth Vaka.
Existing source author comments are retained. Snapshot selection, review isolation
and validation are AI-assisted; this is not a claim of original student authorship.
Third-party packages retain their own licenses and are referenced via manifests.

## 11/13/26 Redesign photography

- `assets/images/lake-poway-phil-konstantin.jpg`: Phil Konstantin, Lake Poway,
  December 10, 2012. [Original](https://commons.wikimedia.org/wiki/File:LakePowayByPhilKonstantin.JPG),
  [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).
- `assets/images/lake-poway-byron-hetrick.jpg`: Byron Hetrick, Lake Poway,
  January 19, 2009. [Original](https://commons.wikimedia.org/wiki/File:Lake_Poway.jpg),
  [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/).

Both are real photographs, downloaded from the original Wikimedia Commons files,
resized to 1600 pixels and recompressed as JPEG; CSS crops and darkens them.
These photo derivatives retain their respective ShareAlike licenses. They are
landscape context, not photographs of current emergencies or PNEC volunteers.
Existing image files remain untouched.

- `assets/images/old-poway-heritage-blkmtn.jpg`: BlkMtn, Heritage Museum in
  Old Poway Park, May 16, 2026. [Original and author/license record](https://commons.wikimedia.org/wiki/File:Heritage_Museum,_operated_by_the_Poway_Historical_Society.jpg),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Downloaded from Wikimedia Commons, resized proportionally to 1600 × 1200 with
  macOS sips, recompressed as JPEG, and cropped/darkened only for display.
  This derivative retains CC BY-SA 4.0. No AI-generated imagery is used.

The current fixed hero rotates these three distinct real Poway photographs.
The preceding two-photo implementation record and original assets are preserved.

## OCS navigation and preferences adaptation

The five-category shell and theme picker adapt Open Coding Society's dashboard,
its `ThemeRenderer.swatch` sample/bar/name pattern, preset palette family and
live-preview contrast math. The existing vendored OCS toolkit and Apache-2.0
license remain in `_sass/vendor/ocs/`. PNEC adjusts palette contrast, adds Sunset,
and retains its own API/account/storage contracts. Source URLs and inspected
revision are recorded in [the follow-up audit](docs/NAVIGATION-PREFERENCES.md).

## CPT reference release

OpenAI Codex generated the reference modules in assets/js/cpt, their UI bindings, styles, added interface translations and synthetic tests in scripts/cpt. These are AI-authored reference implementations inspired by team issues #60–64. The students retain their own plans and pre-existing work. Do not submit these references as student-written procedures or evidence of individual authorship. Existing application components retain their original history.
