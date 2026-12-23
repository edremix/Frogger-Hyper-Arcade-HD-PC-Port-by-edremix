Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#pragma once
#include <cstdint>
#include <filesystem>
namespace rex {class Runtime;}
void DumpGuestImage(uint8_t* base, uint32_t address, uint32_t size, const char* name);
void DumpGuestModulesForAnalysis(rex::Runtime* runtime,const std::filesystem::path& assets);

