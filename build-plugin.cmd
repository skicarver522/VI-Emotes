@echo off
setlocal
cd /d "%~dp0"
if not exist "poseplug\build" mkdir "poseplug\build"
cl /nologo /std:c++20 /EHa /O2 /W4 /WX /permissive- /utf-8 /MT /LD /Ithird_party\vise\sdk\include /Foposeplug\build\plugin.obj /Feposeplug\build\vi-emotes-pose.asi poseplug\src\plugin.cpp /link /NOLOGO user32.lib
