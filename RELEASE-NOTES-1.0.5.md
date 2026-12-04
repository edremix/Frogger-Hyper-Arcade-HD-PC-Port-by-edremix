# Frogger Hyper Arcade HD Edition 1.0.5

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Controller correction

When Windows exposes multiple Xbox-compatible controllers, the first controller used now takes player 1. Previously, a Bluetooth Xbox controller could be assigned to player 2 while player 1 remained idle, making the game appear unresponsive despite receiving buttons.

Press Start on your preferred controller. Its assignment stays fixed until it disconnects. Other controllers remain separate, and keyboard input stays available. All connected slots are checked, including when the game only requests player 1.

The affected installation exposed three controllers. The corrected test recorded the active controller moving to player 1, received Start and A, and the user confirmed that control now works. Assignment tests cover secondary controllers, separate multiplayer slots, keyboard input and disconnect handling. Long gameplay remains pending.

## Installation and distribution

Both complete installer editions retain the installation folder selection, including reinstalls, and all previous startup and graphics fixes. Select Xbox controller (USB / Bluetooth) in the launcher. Close the game and back up userdata before reinstalling.

Only the complete Without-ROM installer is intended for GitHub. Supply your own matching game data; no ROM or incremental update is published.
