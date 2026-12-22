@echo off
cd /d "%~dp0"
set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
if not exist "%BLENDER%" (
  echo No se encontro Blender 4.5 en "%BLENDER%"
  pause
  exit /b 1
)
echo Render en 1080x1920. Al final aparece la linea TIEMPO: pasasela a Claude.
"%BLENDER%" --background --factory-startup --python-exit-code 1 --python scripts\escena_madaf_interrogatorio.py -- --render --escala 100
if errorlevel 1 (echo Hubo un error. Copia este texto y pasaselo a Claude.) else (echo Video listo en salida\videos\madaf_01_interrogatorio.mp4)
pause
