import os

# Central configuration for the People Ops Agent Suite
PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "ce-testing-465204")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")

# Default models
DEFAULT_MODEL = "gemini-3.5-flash"

# Automatically inject the active API Key into the environment if not already set
if "GEMINI_API_KEY" not in os.environ:
    os.environ["GEMINI_API_KEY"] = "AIzaSyAr3utjpcEAVfnj3yGB-fKqB11xbj8JFNg"

# Application Data Directory
APP_DATA_DIR = "/Users/parulsahoo/.gemini/antigravity"

