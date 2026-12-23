Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#pragma once
#include <rex/filesystem.h>
#include <filesystem>
#include <cstdlib>

// RecompLauncher provides one writable root. Ordinary launches keep their paths.
inline std::filesystem::path FroggerLauncherData() {
  const wchar_t* value=_wgetenv(L"RECOMPLAUNCHER_DATA");
  return value&&*value?std::filesystem::path(value):std::filesystem::path{};
}
inline std::filesystem::path FroggerAnalysisRoot() {
  auto data=FroggerLauncherData();
  return data.empty()?rex::filesystem::GetExecutableFolder().parent_path()/"analysis":data/"cache"/"analysis";
}
inline std::filesystem::path FroggerOriginalAssets() {
  auto data=FroggerLauncherData();
  return data.empty()?rex::filesystem::GetExecutableFolder().parent_path()/"assets":data/"game"/"assets";
}

