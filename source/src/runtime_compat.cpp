Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// ReXGlue 0.10.1 places each guest function table immediately after its XEX.
// Frogger's 13 AOT XEX files are packed more closely than those tables permit.
// Route table storage into a separate, validated portion of the XEX heap.
// The original dispatcher, table allocator, locks and lookup remain in use.
#include <windows.h>
#include <rex/system/function_dispatcher.h>
#include <rex/logging.h>
#include <array>
#include <cstring>
#include <mutex>
#include <stdexcept>
#include "runtime_compat.h"

namespace {
using InitFn=bool(*)(rex::runtime::FunctionDispatcher*,uint32_t,uint32_t,uint32_t,uint32_t,bool);
InitFn original_init=nullptr;
constexpr uint32_t pool_begin=0x8A000000;
constexpr uint32_t pool_end=0x90000000;
uint32_t cursor=pool_begin;
std::mutex allocation_mutex;

bool InitializeInTablePool(rex::runtime::FunctionDispatcher* self,uint32_t code_base,
    uint32_t code_size,uint32_t image_base,uint32_t image_size,bool entrypoint) {
  std::lock_guard lock(allocation_mutex);
  // All original images must stay below this pool. The original allocator
  // still checks whether the chosen table pages are actually available.
  if(uint64_t(image_base)+image_size>pool_begin) {
    REXLOG_ERROR("Packed-module table pool conflicts with image {:08X}+{:08X}",image_base,image_size);
    return false;
  }
  uint64_t table_size=(uint64_t(code_size)+rex::runtime::FunctionDispatcher::kThunkReserveSize)*2;
  uint64_t next=(uint64_t(cursor)+table_size+0xffff)&~uint64_t(0xffff);
  if(next>pool_end) {
    REXLOG_ERROR("Packed-module function table pool exhausted");
    return false;
  }
  uint32_t table_base=cursor;
  // These two arguments are used only to locate/check table storage by the
  // pinned SDK implementation. Guest code addresses and sizes are unchanged.
  bool result=original_init(self,code_base,code_size,table_base,0,entrypoint);
  if(result) {
    cursor=static_cast<uint32_t>(next);
    REXLOG_INFO("Packed-module table: image {:08X}+{:08X}, code {:08X}+{:08X}, table {:08X}+{:X}",
        image_base,image_size,code_base,code_size,table_base,table_size);
  }
  return result;
}

void AbsoluteJump(uint8_t* output,const void* destination) {
  const uint8_t opcode[]={0xff,0x25,0,0,0,0};
  std::memcpy(output,opcode,sizeof(opcode));
  std::memcpy(output+6,&destination,sizeof(destination));
}
}

void InstallPackedModuleTableFix() {
  static bool installed=false;
  if(installed)return;
  auto module=GetModuleHandleW(L"rexruntime.dll");
  auto* target=reinterpret_cast<uint8_t*>(GetProcAddress(module,
      "?InitializeFunctionTable@FunctionDispatcher@runtime@rex@@QEAA_NIIII_N@Z"));
  auto* image=reinterpret_cast<uint8_t*>(module);
  auto* dos=reinterpret_cast<const IMAGE_DOS_HEADER*>(image);
  auto* pe=image ? reinterpret_cast<const IMAGE_NT_HEADERS64*>(image+dos->e_lfanew) : nullptr;
  // Verified complete, relocation-free instructions in the released 0.10.1
  // x64 binary: eight pushes followed by sub rsp,0xF8. Fail closed on another
  // build rather than relocating unknown machine instructions.
  constexpr std::array<uint8_t,19> prolog={
      0x55,0x41,0x57,0x41,0x56,0x41,0x55,0x41,0x54,0x56,0x57,0x53,
      0x48,0x81,0xec,0xf8,0,0,0};
  if(!target || !pe || pe->FileHeader.TimeDateStamp!=0x6AEE500E ||
      target-image!=0x2760C0 || std::memcmp(target,prolog.data(),prolog.size())!=0)
    throw std::runtime_error("Unsupported rexruntime binary for packed-module compatibility fix");
  auto* trampoline=static_cast<uint8_t*>(VirtualAlloc(nullptr,prolog.size()+14,
      MEM_RESERVE|MEM_COMMIT,PAGE_READWRITE));
  if(!trampoline)throw std::runtime_error("Cannot allocate runtime compatibility trampoline");
  std::memcpy(trampoline,prolog.data(),prolog.size());
  AbsoluteJump(trampoline+prolog.size(),target+prolog.size());
  DWORD previous=0;
  if(!VirtualProtect(trampoline,prolog.size()+14,PAGE_EXECUTE_READ,&previous))
    throw std::runtime_error("Cannot protect runtime compatibility trampoline");
  original_init=reinterpret_cast<InitFn>(trampoline);
  std::array<uint8_t,19> replacement;
  replacement.fill(0x90);
  AbsoluteJump(replacement.data(),reinterpret_cast<void*>(&InitializeInTablePool));
  if(!VirtualProtect(target,replacement.size(),PAGE_EXECUTE_READWRITE,&previous))
    throw std::runtime_error("Cannot install runtime compatibility fix");
  std::memcpy(target,replacement.data(),replacement.size());
  DWORD ignored=0;
  VirtualProtect(target,replacement.size(),previous,&ignored);
  FlushInstructionCache(GetCurrentProcess(),target,replacement.size());
  FlushInstructionCache(GetCurrentProcess(),trampoline,prolog.size()+14);
  installed=true;
  REXLOG_INFO("Installed ReXGlue 0.10.1 packed-module table compatibility fix");
}

