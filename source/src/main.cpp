Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// FroggerRecomp - ReXGlue Recompiled Project

#include "generated/default/FroggerRecomp_init.h"

#include "FroggerRecomp_app.h"

#ifdef _WIN32
void ApplyFroggerAppIcon(rex::ui::Window*) {}
#endif

REX_DEFINE_APP(FroggerRecomp, FroggerrecompApp::Create)


