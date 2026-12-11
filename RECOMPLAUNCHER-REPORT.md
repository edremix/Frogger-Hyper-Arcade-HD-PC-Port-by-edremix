# RecompLauncher integration report - 1.0.6

## What I added

The root `recomplauncher.json` declares the correct repository, named World XBLA
game input and title ID, windowless preparation and direct Play through the same
`Frogger-Launcher.exe`, six existing graphics/controller settings, save backup
paths, game/log/cache folders, folder actions and Windows requirements.

The opt-in `--prepare --game=<path>` mode reuses the existing verified STFS/folder
reader and HD patcher. It prints UTF-8 progress and wrong-input diagnostics,
keeps verified originals for later rebuilds, detects current content, and
recovers cancelled staging runs and interrupted final folder swaps. `--play`
bypasses the GUI, waits for the native child and propagates its exit code.
Big Picture starts fullscreen. Ordinary no-argument entry still opens the GUI.

`RECOMPLAUNCHER_DATA` redirects imported data, preferences, saves, native config,
shader cache, metadata, logs and diagnostic dumps. Native Mono export metadata
also follows the imported original files. The managed game path uses a wide
Windows environment value to avoid an observed accented-path CLI conversion
failure. Normal launches retain their prior paths. Save/config formats and
gameplay are unchanged; there is no old-profile migration code.

The packaging scripts include the manifest in every new package. A separate
full Windows x64 Without-ROM ZIP contains the runtime, importer integrated in
the launch program, delta patches, notices and documentation, without original
game files or mutable state. Existing manual installers remain available. The
public policy explicitly distinguishes this full ZIP from withdrawn incremental
updates. The README has the exact theme-aware RecompLauncher badge.

## What I checked, and how

- Read ADD-SUPPORT.md, the complete DEVELOPERS.md, the official schema, the
  Xbox 360 example and the package-identification section of GAME-SCANNER.md.
- Official JSON Schema Draft 7 validation passed using Python jsonschema.
- Windows native build and both managed program builds passed; their versions
  match 1.0.6. Graphics preference round-trip and fallback checks passed.
- A wrong package was rejected with exit 2 and a UTF-8 `wrong-input game` line.
- Imported the original LIVE package, then verified all 131 original and 131
  enhanced outputs against the project's existing SHA256 manifest.
- Checked extracted-folder input, already-built reuse without a ROM argument,
  recovery of leftover staging and a simulated interrupted swap, and a forced
  content rebuild using the retained original with no package argument.
- A real managed runtime reached the title from a path containing spaces and
  an accented character. Before/after hashes of release files were identical;
  diagnostic dumps went under data/cache. Initial forced-test cleanup timed
  out; the test job ended and no test processes remained. This was not counted
  as a clean-exit test.
- A separate child probe checked all saved options, 32:9/Ultra arguments,
  original textures, Xbox mode, Big Picture fullscreen, waiting for the child
  and exit-code propagation. Ordinary no-argument GUI startup also passed.
- In RecompLauncher 0.95 Beta 1, added the local project as a developer build.
  Its checker accepted the manifest; the two initial hints were absent save
  paths before first play. Easy Setup accepted the original extracted folder,
  completed preparation, wrote the INI defaults and displayed Ready to play.
  Play reached the title visibly. Closing the game returned to the launcher;
  the log records normal shutdown. Changing 16:9 to 21:9 wrote `format=1` and
  preserved the other five keys. The launcher then showed its save sync current.
- Verified full portable archive CRCs, root manifest, exact current binary
  bytes, the public file allowlist and SHA256 checksums. No ROM, extracted game
  tree, personal profile, With-ROM installer or incremental update is staged
  for GitHub.
- Searched the game sources, graphics launcher and importer for update checks,
  self-replacement, repair downloads and network calls: none exist. There is
  consequently no self-updater to disable under RECOMPLAUNCHER=1. Setup does
  no downloads and needs no administrator privileges.
- No `dumps` size/CRC32 was invented. The title ID comes from the existing
  project documentation; import verification reuses its pinned per-file
  SHA256 values. RetroAchievements is not declared.

Not tested: Linux, Proton, Steam Deck, macOS, long gameplay, every controller/GPU,
unrestricted Windows install/uninstall registration, package-file selection in
the launcher's UI (the STFS package path was tested through the same CLI), and
cloud restore on a second PC. The cancelled-run test simulated leftover files
and an interrupted swap; it did not kill a live import at every possible point.

## Things that would make the recomp better

- Native Linux/macOS builds (large): more players could run directly, including
  on Steam Deck; this project currently ships Windows Direct3D 12 binaries only.
- Controller-only quitting and broader remapping/glyphs (medium): verify a full
  keyboard-free session and provide PlayStation/Switch prompts and remapping.
  Existing SDL and Xbox backends are retained; controller artwork was not changed.
- Console-native render/default option (small): the HD launcher currently starts
  at 2x or higher; an explicit 1x/original preset would give a closer baseline.
- Fully documented advanced native settings (small): six existing launcher
  settings are exposed; the runtime's other options are not all represented.
- Bounded log retention (small): verify/define rotation for explicit runtime
  log paths so long sessions cannot grow diagnostics indefinitely.
- Recomp Achievements: added in 1.0.7 using the official SDK. The original
  12-achievement / 200-point catalog is read from the player's XEX; native
  unlocks, earlier unlocks, save notifications and toast coordination are
  connected. Beaten/Mastered and custom leaderboards remain separate work.
  See ACHIEVEMENTS.md for scope and developer testing.

## Anything I was not sure about

The current public catalog download contained no matching repository entry,
although this PC's launcher has a historical installed Frogger listing. The
badge therefore uses the documented https://recomplauncher.com fallback instead
of inventing a game ID. A local developer build remains in the user's library.

The local source workspace has no Git repository. The public GitHub repository
is a release/documentation repository, not a complete rebuildable source tree.
Source edits are in the local project; manifest, packaging policy/script,
documentation and badge are published as separate content commits. No upstream
pull request to RecompLauncher or catalog submission was sent.

## Make it yours on RecompLauncher

A free developer account at https://recomplauncher.com/dev, signed in with GitHub,
can claim the repository and manage its page/art, stats and player reports, and
helps new releases reach players faster. This PC already shows edremix signed in
as a verified developer; use that account to check the listing and repository
association. No account, permission or listing settings were changed here.
