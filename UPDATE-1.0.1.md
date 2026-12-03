# Frogger Hyper Arcade HD Edition 1.0.1

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

Fixes the Xbox-only "Sign in Change / You have been signed out, returning to main menu" dialog in the offline Windows port.
Only the sign-in-change dialog request is omitted. The original handler's profile bookkeeping still runs, and other dialogs retain their original implementation.

## Update an existing version 1.0 installation

1. Close the game and launcher.
2. Extract Frogger-Hyper-Arcade-HD-Edition-1.0.1-Update-Without-ROM.zip.
3. Open your existing game installation folder (the folder containing Frogger-Launcher.exe).
4. Back up bin/FroggerRecomp.exe, then copy the extracted bin folder and VERSION into the installation folder, replacing the executable.
5. Launch Frogger-Launcher.exe as usual. No ROM import or reinstallation is required for this update.

The update contains only the replacement native executable, version file and these instructions. It contains no ROM or original game-data tree. Existing assets, HD data, settings and saves are not replaced by the update.

## Fresh installation

Use Frogger-Hyper-Arcade-HD-Edition-1.0.1-Setup-Without-ROM.exe. You must provide your own matching World XBLA package or extracted original game data (title ID 584111F9), as in version 1.0.

## Validation

The original dialog call site and surrounding handler bytes were verified. A fresh-profile regression test explicitly invoked the original Xbox sign-in-change handler: the replacement dialog path was logged, no dialog appeared, and startup continued to the mode-selection menu. Captures were reviewed. No guest assertions or fatal errors were recorded.

This targeted regression does not replace the longer gameplay and platform compatibility tests deferred in version 1.0. Unrestricted Windows shortcut and uninstall registration still require an end-to-end installation test.