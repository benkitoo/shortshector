@echo off
cd /d "%~dp0"
set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
if not exist "%BLENDER%" (
  echo No se encontro Blender 4.5 en "%BLENDER%"
  pause
  exit /b 1
)
"%BLENDER%" --background --factory-startup --python-exit-code 1 --python scripts\crear_personaje.py -- --render --escala 50
if errorlevel 1 (echo Hubo un error. Copia este texto y pasaselo a Claude.) else (echo Personaje creado.)
pause
