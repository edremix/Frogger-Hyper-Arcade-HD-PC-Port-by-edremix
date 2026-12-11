# Original achievements

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix supports the
original Xbox 360 achievement catalog: 12 achievements, totaling 200 Gamerscore.
The runtime reads names, descriptions, IDs and points from your own game copy.
The original game decides when each achievement is earned.

| Native ID | Achievement | Original points |
| --- | --- | ---: |
| 1 | Greasy Joystick | 20 |
| 2 | Around the World | 20 |
| 3 | Tongue Tiled! | 10 |
| 4 | Twin Stick | 10 |
| 5 | Go! Frog! Go! | 10 |
| 6 | The Devoted Artist! | 20 |
| 7 | Nostalgia | 10 |
| 8 | Highway Crossing Frog | 20 |
| 9 | Frogger in Love | 10 |
| 10 | Challenged | 50 |
| 11 | Twin Frogs | 10 |
| 12 | Rumble in the Pond! | 10 |

## Standalone and RecompLauncher

New unlocks are saved locally in `userdata/achievements/584111F9.toml`.
Under RecompLauncher this is relative to its per-game data folder, which is
already included in this project's save configuration.

The native game links the Recomp Achievements SDK. When RecompLauncher starts
the game with a session, the game sends its original catalog and new unlocks
directly to the launcher. Previously saved unlocks are marked as earlier
(Casual), rather than newly earned Ranked unlocks. The original save-read completion callback notifies
the launcher about loaded progress. Native notifications respect the launcher's
request to show its own achievement toast.

Outside RecompLauncher the game continues to use local achievements. No Xbox
Live sign-in is required. Original Gamerscore values describe the game's
achievement catalog; this port does not add points to an Xbox account.
RetroAchievements, custom leaderboards and Beaten/Mastered configuration are
separate features and are not declared by this integration.

## Developer verification

Use a separate user-data folder. Remove `RL_SESSION` and set `RL_ACH_TEST=1`
and `RL_ACH_TEST_LOG` to an isolated log path. The SDK logs native catalog and
unlock events without connecting to a real launcher account. Developer input
harness sessions are explicitly marked Casual.

SDK source is pinned to commit `e4646fba61fe46442ccbc87c1690a74dd9b73de5`
in `third_party/recomp-achievements`. Licenses are distributed under
`licenses/RecompAchievements`.

References: [original achievement list](https://www.xboxachievements.com/game/frogger-hyper-arcade/achievements/),
[official SDK integration guide](https://github.com/elripalda/RecompAchievements/blob/main/docs/adding-it.md).
