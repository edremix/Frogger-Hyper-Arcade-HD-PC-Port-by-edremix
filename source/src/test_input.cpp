Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
// Optional developer harness using the SDK's input-driver API. No OS input is
// injected. Normal launches do not create this device or change focus handling.
#include "test_input.h"
#include "generated/default/FroggerRecomp_pch.h"
#include <rex/runtime.h>
#include <rex/input/input_system.h>
#include <rex/logging.h>
#include <rex/ui/presenter.h>
#include <rex/system/interfaces/graphics.h>
#include <rex/system/thread_state.h>
#include <rex/system/function_dispatcher.h>
#include <bit>
#include <windows.h>
#include <atomic>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <mutex>
#include <psapi.h>
#include <dxgi1_4.h>

namespace rex::input {
namespace {
std::atomic<rex::Runtime*> capture_runtime=nullptr;
void Benchmark(const std::string& command) {
  auto* runtime=capture_runtime.load();auto* thread=rex::runtime::ThreadState::Get();
  if(!runtime||!thread)return;
  PPCContext call=*thread->context();call.r1.u32-=0x4000;
  rex::runtime::ResolveIndirectFunction(0x823E7900)(call,runtime->memory()->virtual_membase());
  static uint32_t firstFrame=0;
  static std::chrono::steady_clock::time_point start{};
  if(command=="bench_start") {firstFrame=call.r3.u32;start=std::chrono::steady_clock::now();REXLOG_INFO("BENCH started frame={}",firstFrame);return;}
  if(start==std::chrono::steady_clock::time_point{})return;
  double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
  auto frames=call.r3.u32-firstFrame;
  PROCESS_MEMORY_COUNTERS_EX memory{};memory.cb=sizeof(memory);
  GetProcessMemoryInfo(GetCurrentProcess(),reinterpret_cast<PROCESS_MEMORY_COUNTERS*>(&memory),sizeof(memory));
  REXLOG_INFO("BENCH frames={} seconds={:.3f} fps={:.2f} working_set_mib={:.1f} private_commit_mib={:.1f}",frames,elapsed,frames/elapsed,double(memory.WorkingSetSize)/1048576,double(memory.PrivateUsage)/1048576);
  auto dxgi=GetModuleHandleW(L"dxgi.dll");
  using CreateFactory=HRESULT(WINAPI*)(REFIID,void**);
  auto create=dxgi?reinterpret_cast<CreateFactory>(GetProcAddress(dxgi,"CreateDXGIFactory1")):nullptr;
  IDXGIFactory1* factory=nullptr;
  if(create&&SUCCEEDED(create(__uuidof(IDXGIFactory1),reinterpret_cast<void**>(&factory)))) {
    IDXGIAdapter3* selected=nullptr;SIZE_T dedicated=0;
    for(UINT i=0;;i++) {
      IDXGIAdapter1* adapter=nullptr;if(factory->EnumAdapters1(i,&adapter)==DXGI_ERROR_NOT_FOUND)break;
      if(!adapter)break;
      DXGI_ADAPTER_DESC1 desc{};adapter->GetDesc1(&desc);
      if(desc.DedicatedVideoMemory>dedicated) {
        IDXGIAdapter3* candidate=nullptr;
        if(SUCCEEDED(adapter->QueryInterface(__uuidof(IDXGIAdapter3),reinterpret_cast<void**>(&candidate)))) {
          if(selected)selected->Release();selected=candidate;dedicated=desc.DedicatedVideoMemory;
        }
      }
      adapter->Release();
    }
    if(selected) {
      DXGI_QUERY_VIDEO_MEMORY_INFO info{};
      if(SUCCEEDED(selected->QueryVideoMemoryInfo(0,DXGI_MEMORY_SEGMENT_GROUP_LOCAL,&info)))
        REXLOG_INFO("BENCH_GPU current_local_mib={:.1f} budget_mib={:.1f}",double(info.CurrentUsage)/1048576,double(info.Budget)/1048576);
      selected->Release();
    }
    factory->Release();
  }
  start={};
}
void ProbeCameras(bool fix=false,bool hideTemplate=false,bool scene=false) {
  auto* runtime=capture_runtime.load();
  auto* thread=rex::runtime::ThreadState::Get();
  if(!runtime||!thread)return;
  auto* base=runtime->memory()->virtual_membase();
  PPCContext saved=*thread->context();
  auto call=[&](uint32_t address,uint32_t object=0,uint32_t output=0) {
    PPCContext probe=saved;probe.r1.u32=saved.r1.u32-0x4000;
    probe.r3.u32=object;probe.r4.u32=output;
    rex::runtime::ResolveIndirectFunction(address)(probe,base);
    return probe;
  };
  auto array=call(0x823DF7D8).r3.u32;
  auto count=array?REX_LOAD_U32(array+12):0;
  REXLOG_INFO("DISPLAY_CAMERAS count={}",count);
  if(count>32)return;
  if(scene&&count) {
    auto camera=REX_LOAD_U32(array+16);
    auto object=call(0x823E3E28,camera).r3.u32;
    auto type=call(0x82499F98,object).r3.u32;
    auto objects=call(0x823E2D88,type).r3.u32;
    auto total=objects?REX_LOAD_U32(objects+12):0;
    REXLOG_INFO("DISPLAY_SCENE count={}",total);
    if(total<10000)for(uint32_t i=0;i<total;i++) {
      auto go=REX_LOAD_U32(objects+16+4*i);
      auto text=call(0x823E3078,go).r3.u32;
      std::string name;
      if(text)for(uint32_t n=0;n<REX_LOAD_U32(text+8)&&n<100;n++)name+=char(REX_LOAD_U16(text+12+n*2));
      auto transform=call(0x823E5850,go).r3.u32;
      auto output=saved.r1.u32-0x2000;
      call(0x823E6568,transform,output);
      float pos[3];for(unsigned n=0;n<3;n++)pos[n]=std::bit_cast<float>(REX_LOAD_U32(output+n*4));
      REXLOG_INFO("DISPLAY_OBJECT object={:08X} transform={:08X} name={} pos={},{},{} layer={}",go,transform,name,pos[0],pos[1],pos[2],call(0x823E5E68,go).r3.u32);
    }
  }
  for(uint32_t i=0;i<count;i++) {
    auto camera=REX_LOAD_U32(array+16+i*4);
    auto output=saved.r1.u32-0x2000;
    auto aspect=call(0x823DFFE8,camera).f1.f64;
    auto orthographic=call(0x823DFE10,camera).r3.u32;
    auto nameObject=call(0x823E3078,camera).r3.u32;
    std::string name;
    if(nameObject)for(uint32_t n=0;n<REX_LOAD_U32(nameObject+8)&&n<128;n++)name+=char(REX_LOAD_U16(nameObject+12+n*2));
    REXLOG_INFO("DISPLAY_CAMERA_NAME {} name={} orthographic={} culling_mask={:08X} far_clip={}",i,name,orthographic,call(0x823E00D0,camera).r3.u32,call(0x823DFAF8,camera).f1.f64);
    if(!fix) {
      auto transform=call(0x823E32E8,camera).r3.u32;
      auto root=call(0x823E7108,transform).r3.u32;
      std::vector<std::pair<uint32_t,unsigned>> pending{{root,0}};
      for(size_t t=0;t<pending.size()&&t<400;t++) {
        auto [node,depth]=pending[t];
        auto text=call(0x823E3078,node).r3.u32;
        std::string label;
        if(text)for(uint32_t n=0;n<REX_LOAD_U32(text+8)&&n<100;n++)label+=char(REX_LOAD_U16(text+12+n*2));
        call(0x823E6568,node,output);
        float pos[3];for(unsigned n=0;n<3;n++)pos[n]=std::bit_cast<float>(REX_LOAD_U32(output+n*4));
        REXLOG_INFO("DISPLAY_TREE depth={} node={:08X} name={} pos={},{},{}",depth,node,label,pos[0],pos[1],pos[2]);
        if(depth<2||label=="EditorOnly_ViewMesh") {
          auto renderer=call(0x823E3768,node).r3.u32;
          REXLOG_INFO("DISPLAY_RENDERER name={} renderer={:08X}",label,renderer);
          if(hideTemplate&&renderer&&(label=="_UserInterface"||label=="EditorOnly_ViewMesh"))call(0x823C3320,renderer,0);
        }
        if(hideTemplate&&depth==1&&label=="ScoreObject") {
          auto object=call(0x823E3E28,node).r3.u32;
          call(0x892005C0,object,0);
          REXLOG_INFO("DISPLAY_TEMPLATE hidden {:08X}",object);
        }
        auto children=call(0x823E7168,node).r3.u32;
        if(children<200&&depth<12)for(uint32_t n=0;n<children;n++)pending.push_back({call(0x823E7578,node,n).r3.u32,depth+1});
      }
    }
    if(fix&&orthographic&&aspect>1.8) {
      PPCContext probe=saved;probe.r1.u32=saved.r1.u32-0x4000;probe.r3.u32=camera;probe.f1.f64=20.0;
      rex::runtime::ResolveIndirectFunction(0x823DFB70)(probe,base);
    }
    call(0x823E02D8,camera,output);
    float rect[4];for(unsigned n=0;n<4;n++)rect[n]=std::bit_cast<float>(REX_LOAD_U32(output+n*4));
    call(0x823E0400,camera,output);
    float pixels[4];for(unsigned n=0;n<4;n++)pixels[n]=std::bit_cast<float>(REX_LOAD_U32(output+n*4));
    REXLOG_INFO("DISPLAY_CAMERA {} object={:08X} aspect={} rect={},{},{},{} pixel_rect={},{},{},{}",i,camera,aspect,rect[0],rect[1],rect[2],rect[3],pixels[0],pixels[1],pixels[2],pixels[3]);
  }
}
void CaptureTestFrame(const std::string& path) {
  auto* runtime=capture_runtime.load();
  if(!runtime || !runtime->graphics_system() || !runtime->graphics_system()->presenter())return;
  rex::ui::RawImage image;
  if(!runtime->graphics_system()->presenter()->CaptureGuestOutput(image) || !image.width || !image.height)return;
  BITMAPFILEHEADER file{};BITMAPINFOHEADER info{};
  file.bfType=0x4d42;file.bfOffBits=sizeof(file)+sizeof(info);
  file.bfSize=file.bfOffBits+image.width*image.height*4;
  info.biSize=sizeof(info);info.biWidth=image.width;info.biHeight=-static_cast<LONG>(image.height);
  info.biPlanes=1;info.biBitCount=32;info.biCompression=BI_RGB;
  std::ofstream out(path+".bmp",std::ios::binary);
  out.write(reinterpret_cast<const char*>(&file),sizeof(file));
  out.write(reinterpret_cast<const char*>(&info),sizeof(info));
  std::vector<uint8_t> row(image.width*4);
  for(uint32_t y=0;y<image.height;++y) {
    auto* source=image.data.data()+y*image.stride;
    for(uint32_t x=0;x<image.width;++x) {
      row[x*4]=source[x*4+2];row[x*4+1]=source[x*4+1];row[x*4+2]=source[x*4];row[x*4+3]=255;
    }
    out.write(reinterpret_cast<const char*>(row.data()),row.size());
  }
  REXLOG_INFO("TEST_FRAME captured {}x{} to {}.bmp",image.width,image.height,path);
}
class TestInput final : public InputDriver {
 public:
  explicit TestInput(std::string path):InputDriver(nullptr,0),path_(std::move(path)) {}
  X_STATUS Setup() override {return X_STATUS_SUCCESS;}
  void EnumerateDevices(std::vector<DeviceInfo>& out) override {
    DeviceInfo device; device.id=id_;device.name="Frogger internal test controller";
    device.guid="frogger-test-controller";device.synthetic=true;out.push_back(device);
  }
  X_RESULT GetDeviceState(DeviceId, X_INPUT_STATE* out) override {
    std::lock_guard lock(mutex_);
    auto now=std::chrono::steady_clock::now();
    if(now-last_read_>std::chrono::milliseconds(20)) {
      last_read_=now;
      unsigned value=0;std::ifstream file(path_);std::string command;file>>command;
      if(command=="stop_test") {
        REXLOG_INFO("Internal test process stopped by the developer harness");
        ExitProcess(0);
      }
      if(command=="signin_regression" && !signin_regression_) {
        auto* thread=rex::runtime::ThreadState::Get();
        auto* runtime=capture_runtime.load();
        if(thread && runtime) {
          signin_regression_=true;
          PPCContext probe=*thread->context();
          probe.r1.u32-=0x4000;
          probe.r3.u32=255;
          rex::runtime::ResolveIndirectFunction(0x82404F20)(probe,runtime->memory()->virtual_membase());
          REXLOG_INFO("SIGNIN_REGRESSION original console handler completed");
        }
      }
      if(command=="signin_reset_regression" && !signin_reset_regression_) {
        auto* thread=rex::runtime::ThreadState::Get();
        auto* runtime=capture_runtime.load();
        if(thread && runtime) {
          signin_reset_regression_=true;
          auto* guest_base=runtime->memory()->virtual_membase();
          auto load=[&](uint32_t a){return (uint32_t(guest_base[a])<<24)|(uint32_t(guest_base[a+1])<<16)|(uint32_t(guest_base[a+2])<<8)|guest_base[a+3];};
          auto store=[&](uint32_t a,uint32_t v){for(unsigned n=0;n<4;++n)guest_base[a+n]=uint8_t(v>>(24-8*n));};
          // Use the ordinary poll with a deliberately signed-out console slot.
          // Restore the selected user immediately; never modify profile files.
          const uint32_t primary=load(0x82A68310);
          store(0x82A68310,3);
          PPCContext probe=*thread->context();probe.r1.u32-=0x4000;
          rex::runtime::ResolveIndirectFunction(0x82405B78)(probe,guest_base);
          store(0x82A68310,primary);
          REXLOG_INFO("SIGNIN_RESET_REGRESSION reload_flag={}",guest_base[0x82AD22F5]);
        }
      }
      if(command=="capture") {
        if(!capture_requested_)CaptureTestFrame(path_);
        capture_requested_=true;
      } else {
        capture_requested_=false;
        try {if(!command.empty()){size_t used=0;value=std::stoul(command,&used,16);if(used!=command.size())value=0;}}catch(...){}
      }
      if((command=="camera_probe"||command=="camera_fix"||command=="hide_template"||command=="scene_probe")&&!camera_probed_) {camera_probed_=true;ProbeCameras(command=="camera_fix",command=="hide_template",command=="scene_probe");}
      if(command!="camera_probe"&&command!="camera_fix"&&command!="hide_template"&&command!="scene_probe")camera_probed_=false;
      if((command=="bench_start"||command=="bench_stop")&&command!=last_bench_command_) {last_bench_command_=command;Benchmark(command);}
      if(command!="bench_start"&&command!="bench_stop")last_bench_command_.clear();
      if(command.starts_with("hide_object:")&&command!=last_object_command_) {
        last_object_command_=command;
        try {
          size_t used=0;auto address=std::stoul(command.substr(12),&used,16);
          auto* thread=rex::runtime::ThreadState::Get();auto* runtime=capture_runtime.load();
          if(used==command.size()-12&&address>=0x20000000&&address<0x80000000&&thread&&runtime) {
            PPCContext probe=*thread->context();probe.r1.u32-=0x4000;
            probe.r3.u32=uint32_t(address);probe.r4.u32=0;
            rex::runtime::ResolveIndirectFunction(0x892005C0)(probe,runtime->memory()->virtual_membase());
            REXLOG_INFO("DISPLAY_OBJECT_HIDDEN {:08X}",address);
          }
        }catch(...){}
      }
      uint16_t buttons=static_cast<uint16_t>(value);
      if(buttons!=buttons_) {buttons_=buttons;++packet_;REXLOG_INFO("TEST_INPUT buttons={:04X}",buttons_);}
    }
    *out={};out->packet_number=packet_;out->gamepad.buttons=buttons_;
    return X_ERROR_SUCCESS;
  }
  X_RESULT GetDeviceCapabilities(DeviceId,uint32_t,X_INPUT_CAPABILITIES* out) override {
    *out={};out->type=XINPUT_DEVTYPE_GAMEPAD;out->sub_type=XINPUT_DEVSUBTYPE_GAMEPAD;
    out->gamepad.buttons=0xffff;return X_ERROR_SUCCESS;
  }
  X_RESULT SetDeviceVibration(DeviceId,X_INPUT_VIBRATION*) override {return X_ERROR_SUCCESS;}
  X_RESULT GetDeviceKeystroke(DeviceId,uint32_t,X_INPUT_KEYSTROKE*) override {return X_ERROR_EMPTY;}
 private:
  DeviceId id_=static_cast<DeviceId>(0xF206600000000001ULL);
  std::string path_;
  std::mutex mutex_;
  std::chrono::steady_clock::time_point last_read_{};
  uint16_t buttons_=0;
  uint32_t packet_=1;
  bool capture_requested_=false;
  bool camera_probed_=false;
  bool signin_regression_=false;
  bool signin_reset_regression_=false;
  std::string last_object_command_;
  std::string last_bench_command_;
};
}
}

void ConfigureTestInput(rex::RuntimeConfig& config) {
  auto* path=std::getenv("FROGGER_TEST_INPUT");
  if(!path||!*path)return;
  config.input_factory=[path=std::string(path)](bool tool_mode) {
    auto input=std::make_unique<rex::input::InputSystem>(nullptr);
    auto driver=std::make_unique<rex::input::TestInput>(path);
    driver->Setup();
    input->AddDriver(std::move(driver));
    input->SetDeviceAssignment(std::make_unique<rex::input::SlotAssignment>());
    return input;
  };
}
void EnableBackgroundTestInput(rex::Runtime* runtime) {
  auto* path=std::getenv("FROGGER_TEST_INPUT");
  if(!path||!*path)return;
  auto* input=static_cast<rex::input::InputSystem*>(runtime->input_system());
  input->SetActiveCallback([]{return true;});
  rex::input::capture_runtime.store(runtime);
  REXLOG_INFO("Internal test controller enabled; OS keyboard/mouse are not injected");
}

