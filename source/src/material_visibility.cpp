Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#include "generated/default/FroggerRecomp_init.h"
#include <rex/logging.h>
#include <cstdlib>
#include <bit>
#include <map>
#include <string>
REX_EXTERN(__imp__sub_823C1D88);
REX_EXTERN(sub_823C1D88) {
  static bool enabled=std::getenv("FROGGER_VISIBILITY_TRACE")!=nullptr;
  if(enabled&&ctx.r5.u32&&ctx.r4.u32) {
    auto text=ctx.r4.u32;auto length=REX_LOAD_U32(text+8);std::string name;
    if(length<80)for(uint32_t i=0;i<length;i++){auto c=REX_LOAD_U16(text+12+i*2);name+=c<128?char(c):'?';}
    static std::map<std::pair<uint32_t,std::string>,unsigned> counts;
    if(++counts[{ctx.r3.u32,name}]<=4) {
      auto color=ctx.r5.u32;
      REXLOG_INFO("FROG_COLOR material={:08X} property={} lr={:08X} rgba={},{},{},{}",ctx.r3.u32,name,uint32_t(ctx.lr),
          std::bit_cast<float>(REX_LOAD_U32(color)),std::bit_cast<float>(REX_LOAD_U32(color+4)),
          std::bit_cast<float>(REX_LOAD_U32(color+8)),std::bit_cast<float>(REX_LOAD_U32(color+12)));
    }
  }
  __imp__sub_823C1D88(ctx,base);
}

