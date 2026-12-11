# Public release policy

Publish only complete Without-ROM releases on GitHub, with installation instructions, release notes and checksums. Alongside the existing installers, RecompLauncher uses the full portable Windows-x64-Without-ROM ZIP built by `tools/package_recomplauncher.py`. This is a complete release, never an incremental update ZIP. Do not upload local portable packages containing game data or With-ROM installers.

Build the current applications and installers first, then run `tools/installer/stage_public_release.py`. It stages an explicit full-release allowlist and rejects update ZIPs. Previously published versions remain historical; do not silently replace their executables.
