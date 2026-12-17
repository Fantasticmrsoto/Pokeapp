import os
import secrets

from dotenv import load_dotenv

# Lee las variables del archivo .env (si existe)
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    # Sin .env se genera una clave temporal: funciona, pero las sesiones se cierran al reiniciar
    SECRET_KEY = secrets.token_hex(32)
    print("AVISO: no hay SECRET_KEY en .env; se usará una clave temporal.")

MINUTOS_TOKEN = int(os.getenv("MINUTOS_TOKEN", "60"))
DB_PATH = os.getenv("DB_PATH", "usuarios.db")
