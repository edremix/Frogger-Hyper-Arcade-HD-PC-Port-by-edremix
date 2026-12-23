Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#include "generated/default/FroggerRecomp_init.h"
#include <rex/logging.h>
#include <cstdlib>
#include <cerrno>

namespace {
struct DisplaySize {int width=1280,height=720;};
const DisplaySize& Size() {
  static const DisplaySize value=[] {
    DisplaySize result;
    auto* w=std::getenv("FROGGER_RENDER_WIDTH");
    auto* h=std::getenv("FROGGER_RENDER_HEIGHT");
    if(!w&&!h)return result;
    auto parse=[](const char* text) -> long {
      if(!text||!*text)return 0;
      char* end=nullptr;errno=0;
      long number=std::strtol(text,&end,10);
      return errno||*end?0:number;
    };
    auto width=parse(w),height=parse(h);
    // GfxDevice360 reserves only 832 EDRAM tiles for this backbuffer.
    // Supersampling belongs in the renderer, after this guest allocation.
    if(width<640||width>3840||height<480||height>2160||
       ((width+79)/80)*((height+15)/16)*80*16*4>832*5120) {
      REXLOG_WARN("FROG_DISPLAY rejected unsafe base dimensions; using 1280x720");
      return result;
    }
    result.width=int(width);result.height=int(height);return result;
  }();
  return value;
}
int Width() {return Size().width;}
int Height() {return Size().height;}
}
extern "C" int FroggerRenderWidth() {return Width();}
extern "C" int FroggerRenderHeight() {return Height();}

// Xbox ScreenManager reports constants rather than the configured video mode.
// These values feed Unity's automatic camera aspect and screen-space layout.
REX_EXTERN(sub_823FB7F8) {ctx.r3.u64=Width();}
REX_EXTERN(sub_823FB800) {ctx.r3.u64=Height();}

REX_EXTERN(__imp__sub_822ECFC0);
REX_EXTERN(sub_822ECFC0) {
  auto width=Width();
  auto height=Height();
  if(width!=1280||height!=720) {
    REXLOG_INFO("FROG_DISPLAY resolution request {}x{} -> {}x{}",ctx.r4.u32,ctx.r5.u32,width,height);
    ctx.r4.u32=width;ctx.r5.u32=height;
  }
  __imp__sub_822ECFC0(ctx,base);
}
REX_EXTERN(__imp__sub_822ECF48);
REX_EXTERN(sub_822ECF48) {
  __imp__sub_822ECF48(ctx,base);
  auto width=Width();
  auto height=Height();
  if(width==1280&&height==720)return;
  static uint32_t initialized=0;
  auto object=ctx.r3.u32;
  if(!object||object==initialized)return;
  initialized=object;
  REXLOG_INFO("FROG_DISPLAY screen={:08X} vtable={:08X} width_getter={:08X} height_getter={:08X}",object,REX_LOAD_U32(object),REX_LOAD_U32(REX_LOAD_U32(object)+56),REX_LOAD_U32(REX_LOAD_U32(object)+60));
  PPCContext request=ctx;
  request.r3.u32=object;request.r4.u32=width;request.r5.u32=height;
  request.r6.u32=1;request.r7.u32=60;
  __imp__sub_822ECFC0(request,base);
}

