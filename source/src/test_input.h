#pragma once
namespace rex { struct RuntimeConfig; class Runtime; }
void ConfigureTestInput(rex::RuntimeConfig& config);
void EnableBackgroundTestInput(rex::Runtime* runtime);
