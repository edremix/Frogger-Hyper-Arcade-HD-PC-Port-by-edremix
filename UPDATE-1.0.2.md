# Version 1.0.2 — application and installer refresh

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

Includes the tested 1.0.1 correction for the Xbox-only Sign in Change popup. All current game, launcher, compatibility launcher and ROM-import helper builds now carry version 1.0.2. Both local installer variants and the portable distribution use the corrected game executable. GitHub distributes only Without-ROM setup/update packages.

## Update an existing installation

Close the game and launcher. Back up bin/FroggerRecomp.exe, Frogger-Launcher.exe and Frogger-Grafik.exe. Extract the Update-Without-ROM ZIP into the existing game folder (the folder containing Frogger-Launcher.exe), replacing the supplied program files and VERSION. Existing assets, graphics preferences and saves are not included in the update and are retained. No ROM import is needed for an existing installation.

For a fresh installation use the Without-ROM setup and provide your own matching unmodified World XBLA package or extracted game folder (title ID 584111F9). No ROM is supplied or downloaded by this public edition.

The original sign-in handler retains profile bookkeeping. Only its console sign-in-change dialog is omitted; unrelated dialogs keep their original code path. Fresh-profile title and mode selection were checked with an explicit invocation of the original handler, without the popup or checked guest failures.

Long playthroughs and exhaustive platform tests remain deferred. Unrestricted Windows shortcut/uninstall registration still needs a full installation test. SHA256SUMS.txt lists the attached file hashes.
