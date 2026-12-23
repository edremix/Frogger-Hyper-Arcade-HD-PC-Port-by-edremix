Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// Keep Unity's sign-in bookkeeping, but omit the console-only sign-in-change
// dialog in the offline Windows port. Do not suppress unrelated dialogs.
#include "generated/default/FroggerRecomp_init.h"
#include <rex/logging.h>
#include <atomic>

REX_EXTERN(__imp__sub_824076E8);
REX_EXTERN(sub_824076E8) {
  // The byte-verified call at 82404FC0 is the dialog request in the original
  // sign-in-change handler (82404F20). A zero result means no asynchronous
  // console dialog was opened, so the handler does not queue a sign-out event.
  if (ctx.lr == 0x82404FC4) {
    static std::atomic<bool> reported{false};
    if (!reported.exchange(true))
      REXLOG_INFO("OFFLINE_SIGNIN omitted Xbox sign-in-change dialog; local profile retained");
    ctx.r3.u64 = 0;
    return;
  }
  __imp__sub_824076E8(ctx, base);
}

REX_EXTERN(__imp__sub_82407480);
REX_EXTERN(sub_82407480) {
  // The same poll that requests the console sign-out dialog independently
  // sets Unity's reload flag. Omitting only the dialog leaves this reset live.
  // A fixed local PC profile has no Xbox account session to sign out of.
  // Keep every other flag writer, including explicit clears, unchanged.
  if (ctx.r3.u32 == 1 &&
      (ctx.lr == 0x82405BD4 || ctx.lr == 0x82405C44)) {
    static std::atomic<bool> reported{false};
    if (!reported.exchange(true))
      REXLOG_INFO("OFFLINE_SIGNIN omitted Xbox sign-out reload request; primary_user={} caller={:08X}",
          REX_LOAD_U32(0x82A68310), uint32_t(ctx.lr));
    return;
  }
  __imp__sub_82407480(ctx, base);
}

