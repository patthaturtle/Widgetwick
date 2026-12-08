@echo off
setlocal enabledelayedexpansion

REM Local Windows release build script for Widgetwick (C++ + Qt 6)
REM Requires: Visual Studio 2022 (or Build Tools), CMake, Python 3, and Qt 6 (set QT6_DIR if not in PATH)

if not defined QT6_DIR (
    echo Note: QT6_DIR is not set. Relying on Qt6 being in PATH / CMAKE_PREFIX_PATH.
) else (
    set "CMAKE_PREFIX_PATH=%QT6_DIR%"
    set "PATH=%QT6_DIR%\bin;%PATH%"
)

echo === Syncing QML from desktop_widget ===
python "%~dp0scripts\sync_qml_from_desktop_widget.py"
if errorlevel 1 exit /b 1

echo === Configuring Widgetwick (Release, packed assets.rcc) ===
cmake -S "%~dp0." -B "%~dp0build-win" -G "Visual Studio 17 2022" -A x64 -DWIDGETWICK_PACK_ASSETS=ON
if errorlevel 1 exit /b 1

echo === Building Widgetwick.exe + assets.rcc ===
cmake --build "%~dp0build-win" --config Release --parallel
if errorlevel 1 exit /b 1

echo === Deploying Qt DLLs, QML plugins & License Notices ===
set "DIST=%~dp0dist\Widgetwick"
if exist "%DIST%" rmdir /s /q "%DIST%"
mkdir "%DIST%"
copy /y "%~dp0build-win\Release\Widgetwick.exe" "%DIST%\" >nul
copy /y "%~dp0build-win\Release\assets.rcc" "%DIST%\" >nul
xcopy /e /i /y "%~dp0build-win\Release\qml" "%DIST%\qml" >nul

if exist "%~dp0..\LICENSE" copy /y "%~dp0..\LICENSE" "%DIST%\" >nul
if exist "%~dp0..\THIRD_PARTY_NOTICES.md" copy /y "%~dp0..\THIRD_PARTY_NOTICES.md" "%DIST%\" >nul
if exist "%~dp0..\licenses" xcopy /e /i /y "%~dp0..\licenses" "%DIST%\licenses" >nul

windeployqt --release --no-translations --compiler-runtime --qmldir "%DIST%\qml" "%DIST%\Widgetwick.exe"
if errorlevel 1 exit /b 1

echo.
echo === Done! Run: %DIST%\Widgetwick.exe ===
endlocal
