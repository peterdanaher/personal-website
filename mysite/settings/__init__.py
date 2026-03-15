import os
from dotenv import load_dotenv
from pathlib import Path

from .base import *

BASE_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(BASE_DIR / ".env")

DEBUG = os.getenv("DEBUG", "False") == "True"

if DEBUG:
    from .dev import *
else:
    from .prod import *