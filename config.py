import os
import random
from dotenv import load_dotenv

load_dotenv()

# APIs
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# YouTube
YOUTUBE_CLIENT_SECRETS_FILE = os.getenv("YOUTUBE_CLIENT_SECRETS_FILE", "client_secrets.json")
YOUTUBE_CREDENTIALS_FILE = os.getenv("YOUTUBE_CREDENTIALS_FILE", "youtube_credentials.json")
YOUTUBE_CHANNEL_NAME = os.getenv("YOUTUBE_CHANNEL_NAME", "Música Cristiana")

# Contenido
_themes_raw = os.getenv("SONG_THEMES", "adoracion,alabanza,fe,esperanza,amor")
SONG_THEMES = [t.strip() for t in _themes_raw.split(",")]
LYRICS_LANGUAGE = os.getenv("LYRICS_LANGUAGE", "español")
MUSIC_DURATION = int(os.getenv("MUSIC_DURATION", "180"))

# Video
VIDEO_WIDTH = int(os.getenv("VIDEO_WIDTH", "1920"))
VIDEO_HEIGHT = int(os.getenv("VIDEO_HEIGHT", "1080"))
VIDEO_FPS = int(os.getenv("VIDEO_FPS", "24"))

# Directorio de salida
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_random_theme() -> str:
    return random.choice(SONG_THEMES)
