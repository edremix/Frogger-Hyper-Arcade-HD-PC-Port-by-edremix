Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#pragma once
#include <rex/ui/overlay/achievement_notification.h>
namespace rex { class Runtime; namespace ui { class ImGuiDrawer; } }
void InitializeFroggerAchievements(rex::Runtime* runtime);
void CreateFroggerAchievementsPump(rex::ui::ImGuiDrawer* drawer);
void ShutdownFroggerAchievements();
std::unique_ptr<rex::ui::AchievementNotificationDialog> WrapFroggerAchievementNotification(
    rex::ui::ImGuiDrawer* drawer,
    std::unique_ptr<rex::ui::AchievementNotificationDialog> original);

