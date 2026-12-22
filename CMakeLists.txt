cmake_minimum_required(VERSION 3.16...3.28)
project(I131_IsolationRoom_G4 VERSION 1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

option(WITH_GEANT4_UIVIS "Build with Geant4 UI and Vis drivers" ON)
option(DOWNLOAD_ICRP110_DATA "Automatically download official CERN ICRP110 voxel phantom dataset (~40 MB)" OFF)

if(WITH_GEANT4_UIVIS)
  find_package(Geant4 REQUIRED ui_all vis_all)
else()
  find_package(Geant4 REQUIRED)
endif()

include(${Geant4_USE_FILE})

file(GLOB sources ${PROJECT_SOURCE_DIR}/src/*.cc)
file(GLOB headers ${PROJECT_SOURCE_DIR}/include/*.hh)

add_executable(i131_room_sim ${PROJECT_SOURCE_DIR}/main.cc ${sources} ${headers})
target_include_directories(i131_room_sim PRIVATE ${PROJECT_SOURCE_DIR}/include)
target_link_libraries(i131_room_sim PRIVATE ${Geant4_LIBRARIES})

if(MSVC)
  target_compile_options(i131_room_sim PRIVATE /W3 /EHsc /bigobj)
  target_compile_definitions(i131_room_sim PRIVATE _USE_MATH_DEFINES NOMINMAX)
endif()

# Optional automatic download of official ICRP 110 AM/AF voxel data from CERN
if(DOWNLOAD_ICRP110_DATA)
  include(ExternalProject)
  ExternalProject_Add(ICRPdata
    SOURCE_DIR ${PROJECT_BINARY_DIR}/ICRPdata
    URL https://cern.ch/geant4-data/datasets/examples/advanced/ICRP110Phantoms/ICRPdata.tar.gz
    URL_MD5 2aba5409d4e7b7a2f0328e7d3402f187
    CONFIGURE_COMMAND ""
    BUILD_COMMAND ""
    INSTALL_COMMAND ""
  )
  add_dependencies(i131_room_sim ICRPdata)
endif()

# Copy macros, data, and scripts into build directory (and Release subdir for multi-config VS)
set(RUNTIME_FILES
  macros/kgamma_check.mac
  macros/vis.mac
  macros/run_quick_test.mac
  macros/run_all_configs.mac
  data/schedule_48h.json
  scripts/calculate_48h_dose.py
  scripts/run_full_pipeline.ps1
  scripts/run_full_pipeline.bat
)

foreach(_file ${RUNTIME_FILES})
  if(EXISTS "${PROJECT_SOURCE_DIR}/${_file}")
    configure_file(
      ${PROJECT_SOURCE_DIR}/${_file}
      ${PROJECT_BINARY_DIR}/${_file}
      COPYONLY
    )
  endif()
endforeach()

# Ensure output directory exists in build folder
file(MAKE_DIRECTORY ${PROJECT_BINARY_DIR}/output)
