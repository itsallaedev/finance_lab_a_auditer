import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.environ["DB_HOST"]
DB_PORT = int(os.environ["DB_PORT"])
DB_NAME = os.environ["DB_NAME"]

DB_CREDENTIALS = {
    "lecteur": (os.environ["DB_USER_LECTEUR"], os.environ["DB_PASSWORD_LECTEUR"]),
    "gestionnaire": (os.environ["DB_USER_GESTIONNAIRE"], os.environ["DB_PASSWORD_GESTIONNAIRE"]),
    "admin": (os.environ["DB_USER_ADMIN"], os.environ["DB_PASSWORD_ADMIN"]),
}

JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = int(os.environ["JWT_EXPIRE_MINUTES"])

DEBUG = False
