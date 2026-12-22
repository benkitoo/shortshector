@echo off
cd /d "%~dp0"
set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
if not exist "%BLENDER%" (
  echo No se encontro Blender 4.5 en "%BLENDER%"
  pause
  exit /b 1
)
"%BLENDER%" --background --factory-startup --python-exit-code 1 --python scripts\riggear_personaje.py
if errorlevel 1 goto error
"%BLENDER%" --background --factory-startup --python-exit-code 1 --python scripts\probar_rig.py
if errorlevel 1 goto error
echo El rig funciona correctamente.
pause
exit /b 0
:error
echo Hubo un error. Copia este texto y pasaselo a Claude.
pause
exit /b 1
