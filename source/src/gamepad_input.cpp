Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
#include "gamepad_input.h"
#include <rex/input/input_system.h>
#include <rex/input/flags.h>
#include <rex/input/xinput/xinput_input_driver.h>
#include <rex/input/mnk/mnk_input_driver.h>
#include <rex/input/nop/nop_input_driver.h>
#include <rex/logging.h>
#include <windows.h>
#include <cstdlib>
#include <string>
#include <map>
#include <mutex>
#include <atomic>
#include <algorithm>
using namespace rex;
using namespace rex::input;

namespace {
struct PrimaryPad { std::atomic<DeviceId> id{DeviceId::kInvalid}; };
class ActivePadAssignment final : public DeviceAssignment {
 public:
  explicit ActivePadAssignment(std::shared_ptr<PrimaryPad> primary):primary_(primary){}
  void OnDevicesChanged(const std::vector<DeviceInfo>& devices) override {
    devices_=devices;
    auto selected=primary_->id.load();
    if(std::none_of(devices_.begin(),devices_.end(),[&](const auto& d){return d.id==selected;}))
      primary_->id.store(DeviceId::kInvalid);
  }
  void DevicesForUser(uint32_t user,std::vector<DeviceId>& out) const override {
    auto selected=primary_->id.load();
    uint32_t selected_slot=0;
    for(const auto& d:devices_)if(d.id==selected)selected_slot=d.ordinal;
    for(const auto& d:devices_) {
      uint32_t slot=d.synthetic?0:d.ordinal;
      if(!d.synthetic && selected!=DeviceId::kInvalid) {
        if(d.id==selected)slot=0;
        else if(slot==0)slot=selected_slot;
      }
      if(slot==user)out.push_back(d.id);
    }
  }
 private:
  std::shared_ptr<PrimaryPad> primary_;
  std::vector<DeviceInfo> devices_;
};
// Polling may run on guest threads without the UI thread's COM apartment.
void EnsureInputCom() {
  struct Apartment {
    HRESULT result=CoInitializeEx(nullptr,COINIT_MULTITHREADED);
    ~Apartment(){if(SUCCEEDED(result))CoUninitialize();}
  };
  thread_local Apartment apartment;
}
class WindowsGamepad final : public rex::input::InputDriver {
 public:
  explicit WindowsGamepad(std::shared_ptr<PrimaryPad> primary={}):InputDriver(nullptr,0),driver_(nullptr,0),primary_(primary) {
    driver_.set_is_active_callback([this]{return is_active();});
  }
  X_STATUS Setup() override {EnsureInputCom();return driver_.Setup();}
  void EnumerateDevices(std::vector<rex::input::DeviceInfo>& out) override {
    EnsureInputCom();driver_.EnumerateDevices(out);
    // Sample all slots, even if the title only polls guest player 1.
    if(primary_ && (!std::getenv("RECOMPLAUNCHER") || is_active()) && primary_->id.load()==DeviceId::kInvalid) {
      for(const auto& device:out) {
        X_INPUT_STATE state{};
        if(driver_.GetDeviceState(device.id,&state)==X_ERROR_SUCCESS && state.gamepad.buttons) {
          auto expected=DeviceId::kInvalid;
          if(primary_->id.compare_exchange_strong(expected,device.id))
            REXLOG_INFO("GAMEPAD primary controller selected device={}; routed to player 1",uint64_t(device.id));
          break;
        }
      }
    }
    std::lock_guard lock(diagnostic_mutex_);
    if(!enumerated_ || count_!=out.size()) {
      enumerated_=true;count_=out.size();
      REXLOG_INFO("GAMEPAD Windows XInput connected_devices={}",count_);
    }
  }
  X_RESULT GetDeviceState(rex::input::DeviceId id,X_INPUT_STATE* out) override {
    if(std::getenv("RECOMPLAUNCHER") && !is_active()) {
      if(out)*out={};
      return X_ERROR_SUCCESS;
    }
    EnsureInputCom();auto result=driver_.GetDeviceState(id,out);
    if(result==X_ERROR_SUCCESS && out) {
      if(primary_ && out->gamepad.buttons) {
        auto expected=DeviceId::kInvalid;
        if(primary_->id.compare_exchange_strong(expected,id))
          REXLOG_INFO("GAMEPAD primary controller selected device={}; routed to player 1",uint64_t(id));
      }
      std::lock_guard lock(diagnostic_mutex_);
      auto& previous=buttons_[id];
      const uint16_t buttons=out->gamepad.buttons;
      if(buttons!=previous) {
        previous=buttons;
        REXLOG_INFO("GAMEPAD Windows XInput device={} buttons={:04X}",uint64_t(id),buttons);
      }
    }
    return result;
  }
  X_RESULT GetDeviceCapabilities(rex::input::DeviceId id,uint32_t flags,X_INPUT_CAPABILITIES* out) override {EnsureInputCom();return driver_.GetDeviceCapabilities(id,flags,out);}
  X_RESULT SetDeviceVibration(rex::input::DeviceId id,X_INPUT_VIBRATION* out) override {EnsureInputCom();return driver_.SetDeviceVibration(id,out);}
  X_RESULT GetDeviceKeystroke(rex::input::DeviceId id,uint32_t flags,X_INPUT_KEYSTROKE* out) override {EnsureInputCom();return driver_.GetDeviceKeystroke(id,flags,out);}
 private:
  rex::input::xinput::XinputInputDriver driver_;
  bool enumerated_=false;
  size_t count_=0;
  std::map<rex::input::DeviceId,uint16_t> buttons_;
  std::mutex diagnostic_mutex_;
  std::shared_ptr<PrimaryPad> primary_;
};
bool XboxPresent() {
  WindowsGamepad probe;
  if(probe.Setup()!=X_STATUS_SUCCESS)return false;
  std::vector<rex::input::DeviceInfo> devices;
  probe.EnumerateDevices(devices);
  return !devices.empty();
}
}
void ConfigureGamepadInput(rex::RuntimeConfig& config) {
  if(std::getenv("FROGGER_TEST_INPUT"))return;
  const char* setting=std::getenv("FROGGER_INPUT_BACKEND");
  const std::string mode=setting?setting:"auto";
  const bool xbox=mode=="xinput" || (mode=="auto" && XboxPresent());
  if(!xbox) {
    REXCVAR_SET(input_backend,std::string("sdl"));
    REXLOG_INFO("GAMEPAD backend=SDL mode={}; keyboard remains enabled",mode);
    return;
  }
  config.input_factory=[](bool tool_mode)->std::unique_ptr<rex::system::IInputSystem> {
    if(tool_mode)return rex::input::CreateDefaultInputSystem(true);
    auto input=std::make_unique<rex::input::InputSystem>(nullptr);
    auto primary=std::make_shared<PrimaryPad>();
    auto pad=std::make_unique<WindowsGamepad>(primary);
    if(pad->Setup()==X_STATUS_SUCCESS)input->AddDriver(std::move(pad));
    auto keyboard=std::make_unique<rex::input::mnk::MnkInputDriver>(nullptr,0);
    if(keyboard->Setup()==X_STATUS_SUCCESS)input->AddDriver(std::move(keyboard));
    input->AddDriver(std::make_unique<rex::input::nop::NopInputDriver>(nullptr,1));
    input->SetDeviceAssignment(std::make_unique<ActivePadAssignment>(primary));
    return input;
  };
  REXLOG_INFO("GAMEPAD backend=Windows XInput mode={}; keyboard remains enabled",mode);
}

