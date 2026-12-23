Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#pragma once
namespace rex { struct RuntimeConfig; class Runtime; }
void ConfigureTestInput(rex::RuntimeConfig& config);
void EnableBackgroundTestInput(rex::Runtime* runtime);

