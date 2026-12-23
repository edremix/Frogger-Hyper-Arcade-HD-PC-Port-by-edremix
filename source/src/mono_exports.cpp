Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// Mono AOT consumes metadata and code-region exports as addresses, not calls.
// ReXGlue's ordinal lookup may wrap an address in a cross-module call thunk
// when the analyzer has registered a function there (including ASCII data
// mistaken for PPC). Preserve the original address for these named exports.
#include "generated/default/FroggerRecomp_init.h"
#include <rex/system/kernel_state.h>
#include <rex/system/user_module.h>
#include <rex/filesystem.h>
#include <fstream>
#include <sstream>
#include <unordered_map>
#include <unordered_set>
#include <mutex>
#include <windows.h>
#include <vector>
#include "project_paths.h"

namespace {
std::string DataExportName(const std::string& path, uint16_t ordinal) {
  static std::mutex mutex;
  static std::unordered_map<std::string,std::unordered_map<uint16_t,std::string>> cache;
  std::lock_guard lock(mutex);
  auto [it,inserted]=cache.try_emplace(path);
  if (inserted) {
    std::string normalized=path;
    for(auto& c:normalized)if(c=='\\')c='/';
    auto name=std::filesystem::path(normalized).filename();
    name.replace_extension(".def");
    auto file=FroggerOriginalAssets()/"Media"/"Managed"/name;
    std::ifstream in(file);
    std::string line;
    while(std::getline(in,line)) {
      std::istringstream fields(line);
      std::string symbol,number;
      if(fields>>symbol>>number; !number.empty()&&number[0]=='@') {
        it->second.emplace(static_cast<uint16_t>(std::stoul(number.substr(1))),symbol);
      }
    }
  }
  auto found=it->second.find(ordinal);
  if(found==it->second.end())return {};
  static const std::unordered_set<std::string> data={
    "methods","methods_end","code_offsets","method_info_offsets",
    "extra_method_table","extra_method_info_offsets",
    "specific_trampolines","static_rgctx_trampolines","imt_thunks",
    "class_name_table","got_info_offsets","ex_info_offsets","unwind_info",
    "class_info_offsets","plt","plt_end","mono_image_table","mono_aot_got_addr",
    "mono_aot_file_info","blob","mono_assembly_guid","mono_aot_version",
    "mono_runtime_version","mem_end","mono_aot_opt_flags"
  };
  return (data.contains(found->second)||found->second.ends_with("_p"))?found->second:std::string{};
}
}

// Game's GetProcAddress(HMODULE, ordinal) wrapper; retain its validation and
// error handling, then correct only the address representation of data exports.
REX_EXTERN(sub_827115A0) {
  uint32_t handle=ctx.r3.u32;
  uint32_t ordinal=ctx.r4.u32;
  __imp__sub_827115A0(ctx,base);
  if(!handle || !ctx.r3.u32 || ordinal>0xffff)return;
  auto* state=rex::system::kernel_state();
  auto module=rex::system::XModule::GetFromHModule(state,base+handle);
  if(!module || module->module_type()!=rex::system::XModule::ModuleType::kUserModule)return;
  // Keep a local decoded image for checking missing AOT function boundaries.
  // Read page by page so uncommitted gaps do not cause a guest-memory fault.
  static std::mutex dump_mutex;
  static std::unordered_set<std::string> dumped;
  {
    std::lock_guard lock(dump_mutex);
    if(dumped.insert(module->path()).second) {
      auto* image=module->processor_module();
      uint32_t image_base=image->base_address();
      uint32_t image_size=image->image_size();
      if(image_size && image_size<64*1024*1024) {
        auto root=FroggerAnalysisRoot();
        std::filesystem::create_directories(root);
        std::string path=module->path();
        for(auto& c:path)if(c=='\\')c='/';
        std::ofstream out(root/(std::filesystem::path(path).filename().string()+".memory.bin"),std::ios::binary);
        for(uint32_t offset=0;offset<image_size;offset+=4096) {
          char page[4096]{};
          auto length=std::min<uint32_t>(4096,image_size-offset);
          SIZE_T read=0;
          ReadProcessMemory(GetCurrentProcess(),base+image_base+offset,page,length,&read);
          out.write(page,length);
        }
      }
    }
  }
  auto name=DataExportName(module->path(),static_cast<uint16_t>(ordinal));
  if(name.empty())return;
  uint32_t raw=module->GetProcAddressByOrdinal(static_cast<uint16_t>(ordinal),0);
  if(raw && raw!=ctx.r3.u32) {
    REXLOG_INFO("Mono AOT data export {}: thunk {:08X} -> original {:08X}",name,ctx.r3.u32,raw);
    ctx.r3.u64=raw;
  }
}

