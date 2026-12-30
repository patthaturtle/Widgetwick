cmake_minimum_required(VERSION 3.21)
project(Widgetwick VERSION 1.3.1 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)
set(CMAKE_AUTORCC ON)

option(WIDGETWICK_PACK_ASSETS "Pack runtime PNG assets into a compiled binary assets.rcc archive" ON)

find_package(Qt6 REQUIRED COMPONENTS Core Gui Qml Quick QuickControls2 Network Widgets)

qt_standard_project_setup(REQUIRES 6.5)

set(WIDGETWICK_SOURCES
    src/main.cpp
    src/WidgetwickHost.h
    src/WidgetwickHost.cpp
    resources/app_icon.qrc
)

if(WIN32)
    list(APPEND WIDGETWICK_SOURCES resources/widgetwick.rc)
    add_executable(Widgetwick WIN32 ${WIDGETWICK_SOURCES})
elseif(APPLE)
    enable_language(OBJCXX)
    list(APPEND WIDGETWICK_SOURCES
        src/MacDesktopPin.h
        src/MacDesktopPin.mm
    )
    add_executable(Widgetwick MACOSX_BUNDLE ${WIDGETWICK_SOURCES})
    set_target_properties(Widgetwick PROPERTIES
        MACOSX_BUNDLE_BUNDLE_NAME "Widgetwick"
        MACOSX_BUNDLE_GUI_IDENTIFIER "com.widgetwick.app"
        MACOSX_BUNDLE_BUNDLE_VERSION "${PROJECT_VERSION}"
        MACOSX_BUNDLE_SHORT_VERSION_STRING "${PROJECT_VERSION}"
    )
else()
    add_executable(Widgetwick ${WIDGETWICK_SOURCES})
endif()

target_compile_definitions(Widgetwick PRIVATE
    WIDGETWICK_VERSION="${PROJECT_VERSION}"
)

target_link_libraries(Widgetwick PRIVATE
    Qt6::Core
    Qt6::Gui
    Qt6::Qml
    Qt6::Quick
    Qt6::QuickControls2
    Qt6::Network
    Qt6::Widgets
)

if(WIN32)
    target_link_libraries(Widgetwick PRIVATE user32 crypt32)
elseif(APPLE)
    target_link_libraries(Widgetwick PRIVATE "-framework AppKit" "-framework CoreGraphics")
endif()

# Always sync qml/ next to the built executable so QML-only edits are picked up immediately
if(WIN32)
    add_custom_target(Widgetwick_sync_qml ALL
        COMMAND ${CMAKE_COMMAND} -E copy_directory
            "${CMAKE_CURRENT_SOURCE_DIR}/qml"
            "$<TARGET_FILE_DIR:Widgetwick>/qml"
        COMMAND ${CMAKE_COMMAND} -E rm -f
            "$<TARGET_FILE_DIR:Widgetwick>/qml/MainLayerShell.qml"
        COMMENT "Syncing QML files to output directory"
    )
elseif(APPLE)
    add_custom_target(Widgetwick_sync_qml ALL
        COMMAND ${CMAKE_COMMAND} -E copy_directory
            "${CMAKE_CURRENT_SOURCE_DIR}/qml"
            "$<TARGET_FILE_DIR:Widgetwick>/qml"
        COMMAND ${CMAKE_COMMAND} -E rm -f
            "$<TARGET_FILE_DIR:Widgetwick>/qml/MainLayerShell.qml"
        COMMENT "Syncing QML files to macOS app bundle"
    )
else()
    add_custom_target(Widgetwick_sync_qml ALL
        COMMAND ${CMAKE_COMMAND} -E copy_directory
            "${CMAKE_CURRENT_SOURCE_DIR}/qml"
            "$<TARGET_FILE_DIR:Widgetwick>/qml"
        COMMENT "Syncing QML files to output directory"
    )
endif()
add_dependencies(Widgetwick_sync_qml Widgetwick)

# Pack runtime PNG assets + 4 OGA runtime addons into a single compiled binary assets.rcc
# (no loose/extractable third-party PNGs in distributed releases!)
set(WIDGETWICK_APP_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../app")
if(WIDGETWICK_PACK_ASSETS AND EXISTS "${WIDGETWICK_APP_DIR}/assets")
    find_package(Python3 REQUIRED COMPONENTS Interpreter)
    set(WIDGETWICK_ASSETS_QRC "${CMAKE_CURRENT_BINARY_DIR}/assets.qrc")
    set(WIDGETWICK_ASSETS_RCC "$<TARGET_FILE_DIR:Widgetwick>/assets.rcc")

    add_custom_target(Widgetwick_pack_assets ALL
        COMMAND "${Python3_EXECUTABLE}"
            "${CMAKE_CURRENT_SOURCE_DIR}/scripts/generate_assets_qrc.py"
            --app-dir "${WIDGETWICK_APP_DIR}"
            --output "${WIDGETWICK_ASSETS_QRC}"
        COMMAND "$<TARGET_FILE:Qt6::rcc>"
            --binary
            --no-compress
            -o "${WIDGETWICK_ASSETS_RCC}"
            "${WIDGETWICK_ASSETS_QRC}"
        COMMENT "Packing runtime assets into compiled binary assets.rcc"
    )
    add_dependencies(Widgetwick_pack_assets Widgetwick)
elseif(NOT EXISTS "${WIDGETWICK_APP_DIR}/assets")
    message(STATUS "Note: app/assets not found; place prebuilt assets.rcc next to Widgetwick to run.")
endif()
