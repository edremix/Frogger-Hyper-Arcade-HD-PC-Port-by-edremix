Attempting to perform the InitializeDefaultDrives operation on the 'FileSystem' provider failed.
# FroggerRecomp - ReXGlue Recompiled Project
#
# SDK boilerplate lives in generated/rexglue.cmake.

cmake_minimum_required(VERSION 3.25)
project(FroggerRecomp LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

include(generated/rexglue.cmake)
add_subdirectory(third_party/recomp-achievements/sdk EXCLUDE_FROM_ALL)

# Sources
set(FROGGERRECOMP_SOURCES
    src/main.cpp
    src/diagnostics.cpp
    src/mono_exports.cpp
    src/runtime_compat.cpp
    src/test_input.cpp
    src/material_visibility.cpp
    src/display.cpp
    src/offline_signin.cpp
    src/gamepad_input.cpp
    src/achievements.cpp
)

if(WIN32)
    add_executable(FroggerRecomp WIN32 ${FROGGERRECOMP_SOURCES})
else()
    add_executable(FroggerRecomp ${FROGGERRECOMP_SOURCES})
endif()

rexglue_setup_target(FroggerRecomp)
target_link_libraries(FroggerRecomp PRIVATE rl_achievements)
if(WIN32)
    target_link_libraries(FroggerRecomp PRIVATE ole32)
endif()
if(TARGET FroggerRecomp_Assembly-CSharp_dll)
    if(TARGET FroggerRecomp_Assembly-CSharp_dll)
    target_sources(FroggerRecomp_Assembly-CSharp_dll PRIVATE src/frog_visibility.cpp src/menu_input.cpp src/save_diagnostics.cpp)
endif()
endif()

if(WIN32)
    target_link_options(FroggerRecomp PRIVATE "LINKER:/MAP" "LINKER:/DEBUG" "LINKER:/OPT:REF" "LINKER:/OPT:ICF")
    get_property(frogger_targets DIRECTORY PROPERTY BUILDSYSTEM_TARGETS)
    foreach(frogger_target IN LISTS frogger_targets)
        get_target_property(frogger_type ${frogger_target} TYPE)
        if(frogger_type STREQUAL "SHARED_LIBRARY")
            target_link_options(${frogger_target} PRIVATE "LINKER:/MAP" "LINKER:/DEBUG" "LINKER:/OPT:REF" "LINKER:/OPT:ICF")
        endif()
    endforeach()
endif()




