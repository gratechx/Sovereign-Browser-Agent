
import os
from dotenv import load_dotenv
load_dotenv()
HEADLESS = os.getenv('HEADLESS', 'true').lower() == 'true'
FRONTEND_ORIGIN = os.getenv('FRONTEND_ORIGIN', '*')
