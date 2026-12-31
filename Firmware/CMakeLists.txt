# Our programs for their chip, the RP2350 on Waveshare's RP2350-Zero. Firmware/build.py calls this; it writes the headers to WRITTEN/<program> before.
cmake_minimum_required(VERSION 3.20)
set(PICO_BOARD waveshare_rp2350_zero)
include($ENV{PICO_SDK_PATH}/external/pico_sdk_import.cmake)
project(OpenMechArm C CXX ASM)
if (PICO_SDK_VERSION_STRING VERSION_LESS 2.3.0)
    message(FATAL_ERROR "Raspberry Pi's pico-sdk has to be 2.3.0 or newer. This one is ${PICO_SDK_VERSION_STRING}")
endif ()
pico_sdk_init()

include(FetchContent)           # newer than its release 1.7.0: that cannot only listen, which the control board's watch has to
FetchContent_Declare(can2040 GIT_REPOSITORY https://github.com/KevinOConnor/can2040.git GIT_TAG 2988d4f11d8bff93f5a3d317fcd5e384a6aa3481)
FetchContent_MakeAvailable(can2040)

pico_init_picotool()            # how the flash is divided (build.py), as the chip reads it
add_custom_command(OUTPUT places.bin COMMAND picotool partition create --quiet ${WRITTEN}/places.json places.bin DEPENDS ${WRITTEN}/places.json)
add_custom_target(places ALL DEPENDS places.bin)

# Runs from memory, not from flash: Firmware/shared/chip/chip.h says why. AS: the same one once more under another name, for the line: it carries the mark "try it first"
function(program NAME)
    cmake_parse_arguments(ITS "" "AS" "SOURCES;FOLDERS;LIBRARIES" ${ARGN})
    list(TRANSFORM ITS_SOURCES PREPEND ${CMAKE_CURRENT_SOURCE_DIR}/)
    file(GLOB FOUND CONFIGURE_DEPENDS ${ITS_SOURCES})
    set_source_files_properties(${FOUND} PROPERTIES COMPILE_OPTIONS "-Wall;-Wextra;-Werror")
    set(FROM ${WRITTEN}/${NAME})
    if (ITS_AS)
        set(NAME ${ITS_AS})
    endif ()
    add_executable(${NAME} ${FOUND} ${can2040_SOURCE_DIR}/src/can2040.c)
    if (ITS_AS)
        target_compile_definitions(${NAME} PRIVATE PICO_CRT0_IMAGE_TYPE_TBYB=1)
    endif ()
    target_include_directories(${NAME} PRIVATE ${FROM} ${WRITTEN} ${ITS_FOLDERS} shared shared/chip ${can2040_SOURCE_DIR}/src)
    target_link_libraries(${NAME} pico_stdlib hardware_pio hardware_watchdog hardware_flash pico_bootrom pico_unique_id cmsis_core ${ITS_LIBRARIES})
    pico_set_binary_type(${NAME} copy_to_ram)
    pico_set_program_name(${NAME} "OpenMechArm ${NAME}")
    pico_hash_binary(${NAME})                                       # the chip looks before each start whether the program is whole, and takes the one in the other place if it is not
    pico_enable_stdio_uart(${NAME} 0)
    pico_enable_stdio_usb(${NAME} 0)
    pico_add_extra_outputs(${NAME})
endfunction()

function(board NAME FOLDER)
    set(ITS_OWN SOURCES shared/*.c shared/chip/*.c ${FOLDER}/*.c ${FOLDER}/chip/*.c FOLDERS ${FOLDER} ${FOLDER}/chip LIBRARIES hardware_i2c hardware_spi)
    program(${NAME} ${ITS_OWN})
    program(${NAME} AS ${NAME}-new ${ITS_OWN})
endfunction()

board(t-board t-board)
board(forearm-board forearm-board)
board(gripper-board tool)
set(BOTH shared/chip/can.c shared/chip/program.c shared/chip/who.c control/chip/place.c)
program(control SOURCES control/core/*.c shared/lines.c control/chip/core/*.c ${BOTH} FOLDERS control/core control/chip control/chip/core LIBRARIES hardware_dma hardware_uart)
program(control-watch SOURCES control/watch/*.c control/core/wire.c control/core/rule.c control/chip/watch/*.c ${BOTH} FOLDERS control/core control/watch control/chip control/chip/watch
        LIBRARIES hardware_adc tinyusb_device)
