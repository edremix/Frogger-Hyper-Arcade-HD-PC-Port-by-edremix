Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// FroggerRecomp - ReXGlue Recompiled Project
//
// Customize your app by overriding virtual hooks from rex::ReXApp.

#pragma once

#include <rex/rex_app.h>
#include <rex/filesystem.h>
#include <rex/runtime.h>
#include "diagnostics.h"
#include "runtime_compat.h"
#include "test_input.h"
#include "gamepad_input.h"
#include "project_paths.h"
#include "achievements.h"
#include <rex/logging/types.h>
#include <cstdlib>

#ifdef _WIN32
void ApplyFroggerAppIcon(rex::ui::Window* window);
#endif

class FroggerrecompApp : public rex::ReXApp {
 public:
  using rex::ReXApp::ReXApp;

#ifdef _WIN32
  bool SetupPresentation() override {
    if (!rex::ReXApp::SetupPresentation()) return false;
    ApplyFroggerAppIcon(window());
    window()->SetTitle("Frogger Hyper Arcade HD Edition XBOX 360 PC-Port by edremix");
    return true;
  }
#endif

  static std::unique_ptr<rex::ui::WindowedApp> Create(
      rex::ui::WindowedAppContext& ctx) {
    return std::unique_ptr<FroggerrecompApp>(new FroggerrecompApp(ctx, "FroggerRecomp",
        PPCImageConfig));
  }

  void OnPreSetup(rex::RuntimeConfig& config) override {
    config.gpu_plugin = "xenos";
    ConfigureGamepadInput(config);
    ConfigureTestInput(config);
  }

  void OnPostSetup() override {
    EnableBackgroundTestInput(runtime());
    InitializeFroggerAchievements(runtime());
  }
  void OnCreateDialogs(rex::ui::ImGuiDrawer* drawer) override {
    CreateFroggerAchievementsPump(drawer);
  }
  void OnShutdown() override { ShutdownFroggerAchievements(); }
  std::unique_ptr<rex::ui::AchievementNotificationDialog>
  CreateAchievementNotificationDialog() override {
    return WrapFroggerAchievementNotification(imgui_drawer(),
        rex::ReXApp::CreateAchievementNotificationDialog());
  }

  void OnPostInitLogging() override {
    InstallPackedModuleTableFix();
  }

  void OnConfigureLogging(rex::LogConfig& config) override {
    auto data=FroggerLauncherData();
    if(!data.empty()) {
      std::filesystem::create_directories(data/"logs");
      config.log_dir=data/"logs";
      config.log_file=data/"logs"/"runtime-graphics.log";
    }
  }

  void OnConfigurePaths(rex::PathConfig& paths) override {
    auto root = rex::filesystem::GetExecutableFolder().parent_path();
    auto data=FroggerLauncherData();
    if(!data.empty()) {
      paths.user_data_root=data/"userdata";
      paths.cache_root=data/"cache";
      paths.config_path=data/"FroggerRecomp.toml";
      paths.metadata_root=data/"metadata";
      const wchar_t* game=_wgetenv(L"FROGGER_GAME_DATA_ROOT");
      paths.game_data_root=game&&*game?std::filesystem::path(game):data/"game"/"assets";
      return;
    }
    if (paths.game_data_root.empty()) paths.game_data_root = root / "assets";
  }

  void OnPostLoadXexImage() override {
    DumpGuestImage(runtime()->memory()->virtual_membase(),REX_IMAGE_BASE,REX_IMAGE_SIZE,
        "default.xex.memory.bin");
    if(std::getenv("FROGGER_DUMP_MODULES"))
      DumpGuestModulesForAnalysis(runtime(),game_data_root());
  }

  // Override virtual hooks for customization:
  // void OnPostInitLogging() override {}
  // void OnPreSetup(rex::RuntimeConfig& config) override {}
  // void OnLoadXexImage(std::string& xex_image) override {}
  // void OnPostLoadXexImage() override {}
  // void OnPostSetup() override {}
  // void OnCreateDialogs(rex::ui::ImGuiDrawer* drawer) override {}
  // std::unique_ptr<rex::ui::ImGuiDialog> CreateAchievementsOverlay() override;
  // std::unique_ptr<rex::ui::AchievementNotificationDialog>
  // CreateAchievementNotificationDialog() override;
  // void OnShutdown() override {}
  // void OnConfigurePaths(rex::PathConfig& paths) override {}
};

