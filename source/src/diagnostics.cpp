Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#include "generated/default/FroggerRecomp_init.h"
#include <windows.h>
#include <string>
#include <rex/filesystem.h>
#include <fstream>
#include <rex/runtime.h>
#include <rex/system/xex_module.h>
#include <vector>
#include "diagnostics.h"
#include "project_paths.h"

void DumpGuestImage(uint8_t* base,uint32_t address,uint32_t size,const char* name) {
  auto root=FroggerAnalysisRoot();
  std::filesystem::create_directories(root);
  std::ofstream out(root/name,std::ios::binary);
  for(uint32_t offset=0;offset<size;offset+=4096) {
    char page[4096]{};
    auto length=std::min<uint32_t>(4096,size-offset);
    SIZE_T read=0;
    ReadProcessMemory(GetCurrentProcess(),base+address+offset,page,length,&read);
    out.write(page,length);
  }
}

void DumpGuestModulesForAnalysis(rex::Runtime* runtime,const std::filesystem::path& assets) {
  // Analysis-only process: decode each original XEX without launching its
  // entry point or any game code. Each image is released before the next one.
  for(const auto& entry:std::filesystem::directory_iterator(assets/"Media"/"Managed")) {
    if(entry.path().extension()!=".xex")continue;
    std::ifstream in(entry.path(),std::ios::binary);
    std::vector<char> bytes((std::istreambuf_iterator<char>(in)),{});
    rex::runtime::XexModule image(runtime->function_dispatcher(),runtime->kernel_state());
    auto name=entry.path().filename().string();
    if(!image.Load(name,entry.path().string(),bytes.data(),bytes.size())) {
      REXLOG_ERROR("Analysis could not decode {}",name);
      ExitProcess(2);
    }
    auto output=name+".memory.bin";
    DumpGuestImage(runtime->memory()->virtual_membase(),image.base_address(),image.image_size(),output.c_str());
    REXLOG_INFO("Decoded {} for local analysis",name);
    image.Unload();
  }
  ExitProcess(0);
}

namespace {
std::string GuestText(uint8_t* base, uint32_t address) {
  if (!address) return "<null>";
  char text[1025]{};
  SIZE_T count = 0;
  ReadProcessMemory(GetCurrentProcess(), base + address, text, 1024, &count);
  std::string out;
  for (SIZE_T i = 0; i < count && text[i]; ++i) {
    unsigned char c = static_cast<unsigned char>(text[i]);
    out += (c >= 32 || c == '\n' || c == '\t') ? text[i] : '.';
  }
  return out.empty() ? "<empty or non-text>" : out;
}
}

REX_EXTERN(sub_824A6678) {
  REXLOG_INFO("MONO log lr={:08X} flags={:X}/{:X} format={} arg={}",
      uint32_t(ctx.lr), ctx.r3.u32, ctx.r4.u32,
      GuestText(base, ctx.r5.u32), GuestText(base, ctx.r6.u32));
  if (uint32_t(ctx.lr) == 0x824F48C4) {
    uint32_t exported = REX_LOAD_U32(ctx.r1.u32 + 96);
    uint32_t image = REX_LOAD_U32(ctx.r21.u32 + 64);
    uint32_t managed = REX_LOAD_U32(image + 40);
    REXLOG_ERROR("AOT GUID export={:08X} '{}' managed={:08X} '{}'",
        exported, GuestText(base, exported), managed, GuestText(base, managed));
  }
  __imp__sub_824A6678(ctx, base);
}

REX_EXTERN(sub_824F4600) {
  auto symbol = GuestText(base, ctx.r5.u32);
  uint32_t output = ctx.r6.u32;
  __imp__sub_824F4600(ctx, base);
  uint32_t address = output ? REX_LOAD_U32(output) : 0;
  REXLOG_DEBUG("AOT export '{}' status={:08X} address={:08X}",
      symbol, ctx.r3.u32, address);
}

REX_EXTERN(sub_824F7658) {
  REXLOG_INFO("Mono code metadata lookup lr={:08X} r3={:08X} address={:08X}",
      uint32_t(ctx.lr),ctx.r3.u32,ctx.r4.u32);
  __imp__sub_824F7658(ctx,base);
}

REX_EXTERN(sub_8297B450) {
  REXLOG_ERROR("Guest assertion lr={:08X} level={} domain={} file={} line={} expression={}",
      uint32_t(ctx.lr),ctx.r4.u32,GuestText(base,ctx.r5.u32),
      GuestText(base,ctx.r6.u32),ctx.r7.u32,GuestText(base,ctx.r8.u32));
  __imp__sub_8297B450(ctx,base);
}

REX_EXTERN(sub_82966B68) {
  REXLOG_ERROR("Guest exit lr={:08X} code={} r22={} format={}",
      uint32_t(ctx.lr), ctx.r3.u32, GuestText(base, ctx.r22.u32),
      GuestText(base, ctx.r29.u32 - 556));
  __imp__sub_82966B68(ctx, base);
}

