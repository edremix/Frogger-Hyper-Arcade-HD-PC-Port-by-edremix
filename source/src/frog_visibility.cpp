Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// Opt-in diagnostics for original managed frog visibility/respawn methods.
#include "generated/Assembly_CSharp_dll/FroggerRecomp_init.h"
#include <rex/logging.h>
#include <cstdlib>
#include <map>
#include <mutex>
#include <array>
#include <bit>
#include <chrono>
#include <fstream>
#include <string>
#include <rex/system/function_dispatcher.h>

namespace {
bool WideDisplay() {
  const char* w=std::getenv("FROGGER_RENDER_WIDTH");
  const char* h=std::getenv("FROGGER_RENDER_HEIGHT");
  return w&&h&&std::atoi(h)>0&&double(std::atoi(w))/std::atoi(h)>1.8;
}
bool Enabled() {static bool enabled=std::getenv("FROGGER_VISIBILITY_TRACE")!=nullptr;return enabled;}
void Trace(const char* name,PPCContext& ctx,uint8_t* base) {
  if(!Enabled())return;
  static std::mutex mutex;
  static std::map<std::pair<const char*,uint32_t>,unsigned> counts;
  std::lock_guard lock(mutex);
  auto object=ctx.r3.u32;
  if(++counts[{name,object}]>24)return;
  REXLOG_INFO("FROG_VIS {} lr={:08X} object={:08X} r4={:08X} r5={:08X} f1={} fields16..40={:08X},{:08X},{:08X},{:08X},{:08X},{:08X},{:08X}",
      name,uint32_t(ctx.lr),object,ctx.r4.u32,ctx.r5.u32,ctx.f1.f64,
      object?REX_LOAD_U32(object+16):0,object?REX_LOAD_U32(object+20):0,
      object?REX_LOAD_U32(object+24):0,object?REX_LOAD_U32(object+28):0,
      object?REX_LOAD_U32(object+32):0,object?REX_LOAD_U32(object+36):0,
      object?REX_LOAD_U32(object+40):0);
}
std::array<float,3> VectorProbe(PPCContext& ctx,uint8_t* base,uint32_t transform,uint32_t getter) {
  PPCContext probe=ctx;
  auto output=ctx.r1.u32-0x1000;
  probe.r1.u32=ctx.r1.u32-0x3000;
  probe.r3.u32=output;probe.r4.u32=transform;
  rex::runtime::ResolveIndirectFunction(getter)(probe,base);
  return {std::bit_cast<float>(REX_LOAD_U32(output)),std::bit_cast<float>(REX_LOAD_U32(output+4)),std::bit_cast<float>(REX_LOAD_U32(output+8))};
}
void State(const char* name,uint32_t object,PPCContext& ctx,uint8_t* base) {
  if(!Enabled()||!object)return;
  auto pivot=REX_LOAD_U32(object+24);
  if(!pivot)return;
  auto position=VectorProbe(ctx,base,pivot,0x89200DD0);
  auto scale=VectorProbe(ctx,base,pivot,0x89201680);
  REXLOG_INFO("FROG_STATE {} object={:08X} id104={} pivot={:08X} position={},{},{} scale={},{},{}",name,object,
      REX_LOAD_U32(object+104),pivot,position[0],position[1],position[2],scale[0],scale[1],scale[2]);
  auto controller=REX_LOAD_U32(object+36);
  auto model=controller?REX_LOAD_U32(controller+24):0;
  if(model) {
    PPCContext probe=ctx;probe.r1.u32=ctx.r1.u32-0x3000;probe.r3.u32=model;
    rex::runtime::ResolveIndirectFunction(0x823E5850)(probe,base);
    auto transform=probe.r3.u32;
    if(transform) {
      auto pos=VectorProbe(ctx,base,transform,0x89200DD0);
      auto size=VectorProbe(ctx,base,transform,0x89201680);
      REXLOG_INFO("FROG_MODEL {} id={} model={:08X} transform={:08X} position={},{},{} scale={},{},{}",name,REX_LOAD_U32(object+104),model,transform,pos[0],pos[1],pos[2],size[0],size[1],size[2]);
    }
  }
}
}
#define FROG_TRACE(address,label) \
  REX_EXTERN(__imp__sub_##address); \
  REX_EXTERN(sub_##address) {Trace(label,ctx,base);__imp__sub_##address(ctx,base);}
FROG_TRACE(880AFAF0,"Activate")
FROG_TRACE(880B22D0,"InstantRespawn")
FROG_TRACE(880B2D00,"RespawnAnim")
FROG_TRACE(880B0E60,"MeshVisible")
FROG_TRACE(880AF3F0,"SetDerez")
FROG_TRACE(8808E2D0,"AnimationUpdate")
FROG_TRACE(8807C470,"MeshSwapEnable")
FROG_TRACE(8807C660,"MeshSwapReset")
FROG_TRACE(8807C790,"MeshSwapSet")

// ZScoreDisplay.Start instantiates the actual HUDs from m_ScoreBase (+16).
// The original scene leaves that source GameObject visible offstage. A wider
// frustum reveals it. Hide only the source after the clones have been created;
// Start explicitly enables each clone, including subsequent reinitializations.
REX_EXTERN(__imp__sub_880D7B60);
REX_EXTERN(sub_880D7B60) {
  const auto object=ctx.r3.u32;
  __imp__sub_880D7B60(ctx,base);
  if(!WideDisplay()||!object)return;
  const auto source=REX_LOAD_U32(object+16);
  if(!source)return;
  PPCContext call=ctx;
  call.r1.u32=ctx.r1.u32-0x3000;
  call.r3.u32=source;call.r4.u32=0;
  rex::runtime::ResolveIndirectFunction(0x892005C0)(call,base);
  REXLOG_INFO("FROG_DISPLAY hidden offstage score template {:08X}",source);
  // m_Camera (+24) is the orthographic HUD camera. Its original far plane
  // includes level meshes which enter its wider frustum. All HUD geometry is
  // within 20 units; the level lies beyond that plane. Keep the full viewport
  // and aspect so post-processing targets retain their full surface pitch.
  auto camera=REX_LOAD_U32(object+24);
  if(!camera)return;
  call=ctx;call.r1.u32-=0x3000;call.r3.u32=camera;
  rex::runtime::ResolveIndirectFunction(0x823DFE10)(call,base);
  if(call.r3.u32) {
    call=ctx;call.r1.u32-=0x3000;call.r3.u32=camera;call.f1.f64=20.0;
    rex::runtime::ResolveIndirectFunction(0x823DFB70)(call,base);
    REXLOG_INFO("FROG_DISPLAY HUD camera {:08X} far plane=20",camera);
  }
}
#define STATE_TRACE(address,label) \
  REX_EXTERN(__imp__sub_##address); \
  REX_EXTERN(sub_##address) {auto object=ctx.r3.u32;Trace(label,ctx,base);__imp__sub_##address(ctx,base);State(label,object,ctx,base);}
STATE_TRACE(880AE840,"Start")
STATE_TRACE(880B1920,"OnRespawn")
STATE_TRACE(880B1A60,"RespawnPlayer")
STATE_TRACE(880B2600,"ReEnable")
STATE_TRACE(880B3B60,"ResetModel")
REX_EXTERN(__imp__sub_880818C0);
REX_EXTERN(__imp__sub_880A1C60);
REX_EXTERN(__imp__sub_880A8F00);
REX_EXTERN(__imp__sub_880A99D0);
REX_EXTERN(sub_880A99D0) {
  // A fresh PC session can reach Classic without the console's player-join
  // callback. SetNumAi(0) then leaves NumPlayers at zero and SpawnFrogs skips
  // its entire instantiation loop. Restore one local human before scene load,
  // before the information screen allocates its per-player preview arrays.
  // Use the original setter so all player counts remain consistent.
  {
    PPCContext probe=ctx;
    probe.r1.u32=ctx.r1.u32-0x3000;
    __imp__sub_880A1C60(probe,base);
    auto manager=probe.r3.u32;
    if(manager) {
      auto players=REX_LOAD_U32(manager+156);
      auto humans=REX_LOAD_U32(manager+176);
      auto ai=REX_LOAD_U32(manager+172);
      if(Enabled())REXLOG_INFO("FROG_SETUP mode={} players={} humans={} ai={}",REX_LOAD_U32(manager+164),players,humans,ai);
      if(players==0&&humans==0&&ai==0) {
        probe=ctx;probe.r1.u32=ctx.r1.u32-0x3000;
        probe.r3.u32=manager;probe.r4.u32=1;
        __imp__sub_880A8F00(probe,base);
        REXLOG_INFO("PC player setup: initialized one local human before scene load (previous player count: 0)");
      }
    }
  }
  __imp__sub_880A99D0(ctx,base);
}
REX_EXTERN(sub_880818C0) {
  if(Enabled()) {
    auto array=REX_LOAD_U32(ctx.r3.u32+24);auto count=array?REX_LOAD_U32(array+12):0;
    if(count&&count<=16) {
      auto color=array+16;std::array<float,4> rgba;
      for(unsigned i=0;i<4;i++)rgba[i]=std::bit_cast<float>(REX_LOAD_U32(color+i*4));
      REXLOG_INFO("FROG_PALETTE count={} first={},{},{},{}",count,rgba[0],rgba[1],rgba[2],rgba[3]);
      auto* test=std::getenv("FROGGER_TEST_FROG_COLOR");
      if(test&&std::string(test)=="white"&&rgba[0]>=0&&rgba[0]<=1&&rgba[1]>=0&&rgba[1]<=1&&rgba[2]>=0&&rgba[2]<=1&&rgba[3]>=0&&rgba[3]<=1) {
        for(unsigned i=0;i<4;i++)REX_STORE_U32(color+i*4,0x3f800000);
        REXLOG_INFO("FROG_PALETTE temporary white-player diagnostic enabled");
      }
    }
  }
  __imp__sub_880818C0(ctx,base);
}
REX_EXTERN(__imp__sub_88088B20);
REX_EXTERN(sub_88088B20) {
  auto object=ctx.r3.u32;__imp__sub_88088B20(ctx,base);
  if(!Enabled())return;
  auto state=REX_LOAD_U32(object+44);
  if(state&&REX_LOAD_U32(state+104)==0) {
    auto* path=std::getenv("FROGGER_TEST_INPUT");std::string command;
    if(path){std::ifstream file(path);file>>command;}
    if(command=="mesh0"||command=="mesh1") {
      auto mesh=REX_LOAD_U32(object+32);
      auto array=mesh?REX_LOAD_U32(mesh+16):0;
      auto count=array?REX_LOAD_U32(array+12):0;
      if(count>=2&&count<=16) {
        PPCContext probe=ctx;probe.r1.u32=ctx.r1.u32-0x3000;probe.r3.u32=mesh;
        probe.f1.f64=(command=="mesh1"?1.25:0.25)/count;
        __imp__sub_8807C790(probe,base);
      }
    }
  }
  static std::map<uint32_t,std::chrono::steady_clock::time_point> last;
  auto now=std::chrono::steady_clock::now();
  if(now-last[object]<std::chrono::seconds(2))return;
  last[object]=now;
  State("InputUpdate",REX_LOAD_U32(object+44),ctx,base);
}
REX_EXTERN(__imp__sub_8810F28C);
REX_EXTERN(sub_8810F28C) {
  auto object=ctx.r3.u32;auto caller=uint32_t(ctx.lr);
  __imp__sub_8810F28C(ctx,base);
  if(Enabled()&&caller==0x8807C7D0) {
    static std::map<uint32_t,unsigned> counts;
    if(++counts[object]<=12)REXLOG_INFO("FROG_ENABLED object={:08X} value={}",object,ctx.r3.u32);
  }
}
REX_EXTERN(__imp__sub_8810E844);
REX_EXTERN(sub_8810E844) {
  auto object=ctx.r3.u32;auto requested=ctx.r4.u32;auto caller=uint32_t(ctx.lr);
  bool report=false;
  if(Enabled()&&(caller==0x8807C868||caller==0x8807C8A8)) {
    static std::map<uint32_t,unsigned> counts;
    report=++counts[object]<=16;
  }
  __imp__sub_8810E844(ctx,base);
  if(report) {
    PPCContext probe=ctx;probe.r1.u32=ctx.r1.u32-0x3000;probe.r3.u32=object;
    rex::runtime::ResolveIndirectFunction(0x823C32A8)(probe,base);
    REXLOG_INFO("FROG_RENDERER lr={:08X} object={:08X} instance={:08X} requested={} actual={}",caller,object,REX_LOAD_U32(object+8),requested,probe.r3.u32);
  }
}

