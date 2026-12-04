# Frogger Hyper Arcade HD Edition 1.0.3

Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix

## Startup reload correction

Earlier builds omitted the Xbox sign-in popup but left a second console sign-out path able to request a title reload. This release also suppresses the two reload requests made by the Xbox sign-out poll for the fixed local PC profile. Other reload-flag writers and unrelated dialogs retain their original code path.

## Full installer only

Standalone update ZIPs are no longer distributed. Use the complete Without-ROM installer and supply your own matching unmodified World XBLA package or extracted game folder, title ID 584111F9. No ROM is supplied or downloaded.

Close the game and launcher before installing. Back up the userdata folder. To retain local settings and saves, choose the existing installation folder. The installer does not ship a user profile. Original source data is read only.

## Validation scope

The original dialog and sign-out-poll call sites were checked against pinned original bytes. A targeted regression invokes the original poll with a deliberately signed-out console slot, then restores the selected user immediately. The expected result is an unchanged zero reload flag and continued mode selection. Results are recorded separately; this note alone is not evidence that every user configuration is fixed.

Long playthroughs and exhaustive GPU/controller tests remain deferred. Unrestricted Windows shortcuts and uninstall registration still need a full installation test.
