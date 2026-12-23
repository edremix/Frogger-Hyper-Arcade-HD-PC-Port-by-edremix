Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// Native Xbox 360 IDs and conditions remain owned by the original game.
// Serialize SDK calls: guest unlocks and the UI frame run on different threads.
#include "achievements.h"
#include <rex/runtime.h>
#include <rex/system/kernel_state.h>
#include <rex/ui/imgui_dialog.h>
#include <rex/logging.h>
#include <rl_achievements.h>
#include <mutex>
#include <cstdlib>

namespace {
std::mutex sdk_mutex;
rex::system::AchievementManager* manager = nullptr;
rex::system::AchievementListenerHandle listener = 0;
bool initialized = false;
rex::ui::ImGuiDialog* pump = nullptr;
class AchievementPump final : public rex::ui::ImGuiDialog {
 public:
  explicit AchievementPump(rex::ui::ImGuiDrawer* drawer) : ImGuiDialog(drawer) {}
 protected:
  void OnDraw(ImGuiIO&) override {
    std::lock_guard lock(sdk_mutex);
    if (initialized) rl_ach_frame();
  }
};
class NotificationProxy final : public rex::ui::AchievementNotificationDialog {
 public:
  NotificationProxy(rex::ui::ImGuiDrawer* drawer,
      std::unique_ptr<rex::ui::AchievementNotificationDialog> original)
      : AchievementNotificationDialog(drawer), original_(std::move(original)) {}
  void Push(const rex::system::AchievementEvent& event) override {
    bool quiet;
    { std::lock_guard lock(sdk_mutex); quiet = initialized && rl_ach_quiet_toasts(); }
    if (!quiet && original_) original_->Push(event);
  }
 private:
  std::unique_ptr<rex::ui::AchievementNotificationDialog> original_;
};
}

void InitializeFroggerAchievements(rex::Runtime* runtime) {
  manager = &runtime->kernel_state()->achievements();
  const auto catalog = manager->ListAchievements();
  uint32_t score = 0;
  {
    std::lock_guard lock(sdk_mutex);
    for (const auto& a : catalog) {
      score += a.gamerscore;
      rl_ach_native_define(a.id, a.label.c_str(), a.description.c_str(), a.gamerscore);
      REXLOG_INFO("FROGGER_ACH id={} score={} title={}", a.id, a.gamerscore, a.label);
    }
    const bool connected = rl_ach_init("x360", nullptr, nullptr) != 0;
    initialized = true;
    if (std::getenv("FROGGER_TEST_INPUT")) rl_ach_casual("developer_test_input");
    for (const auto& a : catalog)
      if (manager->IsUnlocked(a.id)) rl_ach_native_earlier(a.id);
    REXLOG_INFO("FROGGER_ACH catalog={} gamerscore={} connected={}", catalog.size(), score, connected);
  }
  listener = manager->RegisterUnlockCallback([](const rex::system::AchievementEvent& event) {
    std::lock_guard lock(sdk_mutex);
    if (initialized) rl_ach_native(event.achievement.id);
  });
}

std::unique_ptr<rex::ui::AchievementNotificationDialog> WrapFroggerAchievementNotification(
    rex::ui::ImGuiDrawer* drawer,
    std::unique_ptr<rex::ui::AchievementNotificationDialog> original) {
  return std::make_unique<NotificationProxy>(drawer, std::move(original));
}

void CreateFroggerAchievementsPump(rex::ui::ImGuiDrawer* drawer) {
  pump = new AchievementPump(drawer);
}

void ShutdownFroggerAchievements() {
  delete pump;
  pump = nullptr;
  if (manager && listener) manager->UnregisterCallback(listener);
  std::lock_guard lock(sdk_mutex);
  initialized = false;
  rl_ach_shutdown();
  manager = nullptr;
  listener = 0;
}

extern "C" __declspec(dllexport) void FroggerAchievementSaveLoaded() {
  std::lock_guard lock(sdk_mutex);
  if (initialized) rl_ach_save_loaded();
}


