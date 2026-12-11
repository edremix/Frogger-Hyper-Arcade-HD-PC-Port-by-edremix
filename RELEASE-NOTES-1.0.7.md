# Release 1.0.7 — Original achievements

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

- Integrates the official Recomp Achievements SDK in the native game.
- Exports the original 12-achievement catalog, IDs, descriptions and 200-point
  total from the player-provided game copy.
- Forwards genuine Xbox 360 unlocks and preserves local achievement storage.
- Marks pre-existing unlocks as earlier/Casual and reports loaded save data.
- Honors launcher toast preferences; developer input sessions are Casual.
- Includes SDK, cJSON and rcheevos license notices and ACHIEVEMENTS.md.

Verified: native build, original catalog (12/200), Classic gameplay, the
original Twin Stick unlock through Hyper/Retro play, persisted unlock after
restart, earlier/Casual reporting, clean game shutdown, SDK memory-rule tests
and Windows named-pipe reconnect/queue tests. The full set has not been earned
end to end, and live-account ranking/cloud synchronization has not been tested
with synthetic unlocks.

Original Gamerscore describes the Xbox catalog. This port does not award Xbox
Live points. Beaten/Mastered and custom leaderboards are not configured.

Full Without-ROM installer and full Windows portable ZIP are provided;
players supply their own original game. No incremental update archive.

## Post-release performance verification — 11 December 2026

The existing 1.0.7 build supports unlocked framerates and 120+ FPS. Short active Classic tests on a Radeon RX 7900 XT at 32:9 / Fast measured 189.7 GPU-completed frames/s in Hyper and 86.5 in HD NextGen. Performance depends on hardware, visual style and rendering quality. See [PERFORMANCE.md](PERFORMANCE.md) for methodology and scope. No frame-pacing/gameplay patch or replacement release download was needed.
