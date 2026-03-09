from dotenv import load_dotenv
import os

ALGORITHMS = ["HS256"]
ACCESS_TOKEN_LIFETIME = 30
REFRESH_TOKEN_LIFETIME = 7
load_dotenv()
SECRET_KEY = os.getenv('SECRET_KEY')