@echo off
setlocal
cd /d "%~dp0"
if "%~1"=="" (
 echo Usage: test-plugin.cmd clip.vian [skeleton.txt]
 exit /b 2
)
if not exist "poseplug\build" mkdir "poseplug\build"
cl /nologo /std:c++20 /EHsc /O2 /W4 /WX /D_CRT_SECURE_NO_WARNINGS /Foposeplug\build\test_core.obj /Feposeplug\build\test_core.exe poseplug\test\test_core.cpp || exit /b 1
cl /nologo /std:c++20 /EHsc /O2 /W4 /WX /D_CRT_SECURE_NO_WARNINGS /Foposeplug\build\test_v3.obj /Feposeplug\build\test_v3.exe poseplug\test\test_v3.cpp || exit /b 1
cl /nologo /std:c++20 /EHsc /O2 /W4 /WX /Foposeplug\build\test_anatomical.obj /Feposeplug\build\test_anatomical.exe poseplug\test\test_anatomical.cpp || exit /b 1
poseplug\build\test_anatomical.exe || exit /b 1
cl /nologo /std:c++20 /EHsc /O2 /W4 /WX /Foposeplug\build\test_music.obj /Feposeplug\build\test_music.exe poseplug\test\test_music.cpp || exit /b 1
poseplug\build\test_music.exe || exit /b 1
cl /nologo /std:c++20 /EHa /O2 /W4 /WX /permissive- /utf-8 /MT /Ithird_party\vise\sdk\include /Foposeplug\build\test_npc.obj /Feposeplug\build\test_npc.exe poseplug\test\test_npc.cpp /link /NOLOGO user32.lib || exit /b 1
poseplug\build\test_npc.exe || exit /b 1
poseplug\build\test_v3.exe "%~1" || exit /b 1
if not "%~2"=="" poseplug\build\test_core.exe "%~1" "%~2"
