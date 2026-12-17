@echo off
cd /d "%~dp0"
if not exist .instalado (
  echo Instalando dependencias (solo la primera vez)...
  py -m pip install -r requirements.txt && echo ok> .instalado
)
echo Iniciando PokeApp en http://127.0.0.1:8000
start "" cmd /c "timeout /t 3 /nobreak & start http://127.0.0.1:8000"
py -m uvicorn main:app --reload
pause
