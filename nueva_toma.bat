@echo off
chcp 65001 >nul
cd /d "%~dp0"
set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
if not exist "%BLENDER%" (
  echo No se encontro Blender 4.5 en "%BLENDER%"
  pause
  exit /b 1
)
"%BLENDER%" --background --factory-startup --python scripts/crear_toma.py
echo.
echo El video queda en salida\videos\tomas
pause
