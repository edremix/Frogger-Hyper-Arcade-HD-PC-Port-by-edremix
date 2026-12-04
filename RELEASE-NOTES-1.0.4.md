# Frogger Hyper Arcade HD Edition 1.0.4

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Controller support

The launcher now offers Automatic, Xbox controller (USB / Bluetooth), and PlayStation / other controller modes. Automatic selects the Windows XInput path when an Xbox-compatible pad is detected at startup; otherwise it uses the existing SDL path. Select Xbox controller explicitly if you connect it after starting the launcher/game. The selection is saved with graphics preferences. Keyboard controls remain available.

The Xbox path initializes COM on its polling threads, uses the native Windows input driver, and retains per-controller slot assignment. Connection-count and button-change diagnostics appear in runtime-graphics.log. No controller is routed through two backends at once.

## Installation folder

Both installer editions always show Select Destination Location, including reinstall/upgrade runs. Browse to your preferred folder. Back up userdata and close the game before installing into an existing installation.

## Distribution and validation

Only complete Without-ROM installers are published on GitHub. Supply your own matching World XBLA package or extracted game folder (title ID 584111F9). No ROM is distributed or downloaded. Prior startup-reload fixes are retained.

Build, preferences and packaging checks are recorded separately. The Windows Xbox input path reached the title screen, enumerated a device, and received a physical controller Start-button event. Full A/B navigation, gameplay, reconnect and every Bluetooth configuration have not yet been confirmed. Long gameplay and unrestricted installation registration tests remain deferred.
