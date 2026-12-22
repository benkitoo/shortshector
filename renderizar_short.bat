@echo off
cd /d "%~dp0"
set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
if not exist "%BLENDER%" (
  echo No se encontro Blender 4.5 en "%BLENDER%"
  pause
  exit /b 1
)
echo Render de las 13 tomas del caso Madaf en 1080x1920. Si se corta, volve a abrirlo: sigue desde donde quedo.
"%BLENDER%" --background --factory-startup --python-exit-code 1 --python scripts\renderizar_short.py -- --caso madaf %*
if errorlevel 1 (echo Hubo un error. Copia este texto y pasaselo a Claude.) else (echo Tomas listas en salida\videos\madaf)
pause
