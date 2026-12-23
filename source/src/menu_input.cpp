Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#include "generated/Assembly_CSharp_dll/FroggerRecomp_init.h"
#include <rex/logging.h>
#include <cstdlib>
#include <map>
#include <tuple>

namespace {
bool MenuTrace() {
  static bool enabled=std::getenv("FROGGER_MENU_TRACE")!=nullptr;
  return enabled;
}
}
REX_EXTERN(__imp__sub_880C24C0);
REX_EXTERN(sub_880C24C0) {
  auto object=ctx.r3.u32;
  __imp__sub_880C24C0(ctx,base);
  if(!MenuTrace())return;
  auto buttons=REX_LOAD_U32(object+112);
  auto waiting=REX_LOAD_U8(object+142);
  auto back=REX_LOAD_U8(object+101);
  auto direction=REX_LOAD_U8(object+102);
  using State=std::tuple<uint32_t,uint8_t,uint8_t,uint8_t>;
  static std::map<uint32_t,State> last;
  State now{buttons,waiting,back,direction};
  if(last.contains(object)&&last[object]==now)return;
  last[object]=now;
  auto vtable=REX_LOAD_U32(object);
  REXLOG_INFO("MENU_INPUT object={:08X} back_method={:08X} buttons={:08X} wait={} back={} direction={} previous={:08X}",
      object,REX_LOAD_U32(vtable+68),buttons,waiting,back,direction,REX_LOAD_U32(object+28));
}
REX_EXTERN(__imp__sub_880C3360);
REX_EXTERN(sub_880C3360) {
  if(MenuTrace())REXLOG_INFO("MENU_BACK object={:08X} previous={:08X}",ctx.r3.u32,REX_LOAD_U32(ctx.r3.u32+28));
  __imp__sub_880C3360(ctx,base);
}
REX_EXTERN(__imp__sub_880CFD70);
REX_EXTERN(sub_880CFD70) {
  auto object=ctx.r3.u32;
  __imp__sub_880CFD70(ctx,base);
  auto buttons=REX_LOAD_U32(object+44);
  auto previous=REX_LOAD_U32(object+48);
  if(MenuTrace()&&buttons!=previous)REXLOG_INFO("SETTINGS_INPUT object={:08X} buttons={:08X} previous={:08X} menu={:08X}",object,buttons,previous,REX_LOAD_U32(object+36));
}
REX_EXTERN(__imp__sub_880D09B0);
REX_EXTERN(sub_880D09B0) {
  if(MenuTrace())REXLOG_INFO("SETTINGS_BACK object={:08X} menu={:08X}",ctx.r3.u32,REX_LOAD_U32(ctx.r3.u32+36));
  __imp__sub_880D09B0(ctx,base);
}

