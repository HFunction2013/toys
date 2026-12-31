cmake_minimum_required(VERSION 3.15)

# ✅ 你明确要求保留
set(CMAKE_C_COMPILER gcc)
set(CMAKE_CXX_COMPILER g++)
set(CMAKE_RC_COMPILER windres)

project(bf-compiler LANGUAGES CXX RC)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# ======================
# stub.exe
# ======================
add_executable(stub_exe
    stub.cpp
)

target_compile_options(stub_exe PRIVATE
    -Os
    -fno-exceptions
    -fno-rtti
    -fno-unwind-tables
    -fno-asynchronous-unwind-tables
)

target_link_options(stub_exe PRIVATE
    -s
    -Wl,--gc-sections
)

set_target_properties(stub_exe PROPERTIES
    OUTPUT_NAME stub
)

# ======================
# bfc.rc → bfc.o
# ======================
add_custom_command(
    OUTPUT bfc.o
    COMMAND ${CMAKE_RC_COMPILER}
        -O coff
        -o bfc.o
        ${CMAKE_CURRENT_SOURCE_DIR}/bfc.rc
    DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/bfc.rc
    VERBATIM
)

# ======================
# bfc.exe
# ======================
add_executable(bfc_exe
    bfc.cpp
    bfc.o
)

target_compile_options(bfc_exe PRIVATE
    -Os
    -fno-exceptions
    -fno-rtti
    -fno-unwind-tables
    -fno-asynchronous-unwind-tables
)

target_link_options(bfc_exe PRIVATE
    -s
    -Wl,--gc-sections
)

set_target_properties(bfc_exe PROPERTIES
    OUTPUT_NAME bfc
)

add_dependencies(bfc_exe stub_exe)