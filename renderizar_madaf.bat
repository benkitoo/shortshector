@echo off
cd /d "%~dp0"
set "BLENDER=%ProgramFiles%\Blender Foundation\Blender 4.5\blender.exe"
echo Cerra el navegador y otros programas. Puede tardar bastante.
"%BLENDER%" --background --factory-startup --python-exit-code 1 --python scripts\escena_madaf_interrogatorio.py -- --render --escala 50
if errorlevel 1 (echo Hubo un error. Copia este texto y pasaselo a Claude.) else (echo Video listo en salida\videos\madaf_01_interrogatorio.mp4)
pause
