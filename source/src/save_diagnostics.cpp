Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// ZGameSaveManager.CheckBuffer(byte[]) returns void and only prints the bytes
// with Byte.ToString/String.Concat/Debug.Log. It does not validate or change
// the save buffer. Avoid that allocation-heavy managed diagnostic during load.
#include "generated/Assembly_CSharp_dll/FroggerRecomp_init.h"
#include <rex/logging.h>
#include <windows.h>

REX_EXTERN(__imp__sub_880A0710);
REX_EXTERN(sub_880A0710) {
  // ZGameSaveManager.ReadSaveGameComplete: notify before the original code
  // imports saved progress. Writes and debug buffer dumps do not signal loads.
  using NotifySave = void (*)();
  static auto notify_save = reinterpret_cast<NotifySave>(
      GetProcAddress(GetModuleHandleW(nullptr), "FroggerAchievementSaveLoaded"));
  if (notify_save) notify_save();
  __imp__sub_880A0710(ctx, base);
}

extern "C" void FroggerSaveDiagnostic(PPCContext& ctx,uint8_t* base) {
  const auto buffer=ctx.r3.u32;
  if(!buffer) {REXLOG_INFO("SAVE_DIAG no buffer");return;}
  const auto length=REX_LOAD_U32(buffer+12);
  if(length>4096) {
    REXLOG_WARN("SAVE_DIAG omitted oversized debug dump: buffer={:08X} size={}",buffer,length);
    return;
  }
  uint64_t hash=14695981039346656037ull;
  for(uint32_t i=0;i<length;i++) {hash^=REX_LOAD_U8(buffer+16+i);hash*=1099511628211ull;}
  REXLOG_INFO("SAVE_DIAG buffer_size={} diagnostic_hash={:016X}",length,hash);
}
REX_EXTERN(sub_880A10B0) {FroggerSaveDiagnostic(ctx,base);}

