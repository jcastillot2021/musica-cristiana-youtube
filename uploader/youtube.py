"""
Uploader de YouTube usando la YouTube Data API v3.
La primera vez se abre el navegador para autorizar (OAuth2).
Las siguientes veces usa las credenciales guardadas.
"""
import os
import json
import pickle
from datetime import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from config import (
    YOUTUBE_CLIENT_SECRETS_FILE,
    YOUTUBE_CREDENTIALS_FILE,
    YOUTUBE_CHANNEL_NAME,
    OUTPUT_DIR,
)

# Permisos necesarios para subir videos
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

# Categoría: Music = 10
YOUTUBE_CATEGORY_MUSIC = "10"


def upload_to_youtube(video_path: str, song_data: dict) -> str:
    """
    Sube el video a YouTube.

    Args:
        video_path: Ruta al archivo MP4
        song_data: Dict con título, descripción y tags de la canción

    Returns:
        URL del video subido en YouTube
    """
    service = _get_youtube_service()

    title = song_data.get("title", "Música Cristiana")
    description = _build_description(song_data)
    tags = song_data.get("youtube_tags", [])

    # Añadir tags adicionales genéricos
    extra_tags = [
        "música cristiana", "christian music", "adoración", "worship",
        "alabanza", "música gospel", "fe cristiana", YOUTUBE_CHANNEL_NAME,
        datetime.now().strftime("%Y"),
    ]
    all_tags = list(set(tags + extra_tags))[:30]  # YouTube permite máx 30 tags

    print(f"[YOUTUBE] Subiendo video: '{title}'")
    print(f"[YOUTUBE] Tags: {', '.join(all_tags[:5])}...")

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": all_tags,
            "categoryId": YOUTUBE_CATEGORY_MUSIC,
            "defaultLanguage": "es",
        },
        "status": {
            "privacyStatus": "public",
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(
        video_path,
        mimetype="video/mp4",
        resumable=True,
        chunksize=1024 * 1024 * 10,  # 10MB chunks
    )

    request = service.videos().insert(
        part=",".join(body.keys()),
        body=body,
        media_body=media,
    )

    video_id = _execute_upload(request)
    video_url = f"https://www.youtube.com/watch?v={video_id}"
    print(f"[YOUTUBE] ✓ Video subido: {video_url}")

    # Guardar registro del upload
    _save_upload_log(song_data, video_url)

    return video_url


def _execute_upload(request) -> str:
    """Ejecuta la subida con manejo de progreso."""
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            progress = int(status.progress() * 100)
            print(f"[YOUTUBE] Progreso: {progress}%", end="\r")

    print()  # Nueva línea tras el progreso
    return response["id"]


def _get_youtube_service():
    """
    Obtiene el servicio de YouTube API autenticado.
    Si no hay credenciales guardadas, abre el navegador para autorizar.
    """
    creds = None

    # Cargar credenciales guardadas
    if os.path.exists(YOUTUBE_CREDENTIALS_FILE):
        with open(YOUTUBE_CREDENTIALS_FILE, "rb") as f:
            creds = pickle.load(f)

    # Si las credenciales no son válidas, renovar o autenticar
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("[YOUTUBE] Renovando credenciales...")
            creds.refresh(Request())
        else:
            if not os.path.exists(YOUTUBE_CLIENT_SECRETS_FILE):
                raise FileNotFoundError(
                    f"No se encontró '{YOUTUBE_CLIENT_SECRETS_FILE}'.\n"
                    f"Descárgalo desde: https://console.cloud.google.com/\n"
                    f"APIs & Services → Credentials → OAuth 2.0 Client IDs"
                )
            print("[YOUTUBE] Primera autenticación - se abrirá el navegador...")
            flow = InstalledAppFlow.from_client_secrets_file(
                YOUTUBE_CLIENT_SECRETS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Guardar credenciales para el futuro
        with open(YOUTUBE_CREDENTIALS_FILE, "wb") as f:
            pickle.dump(creds, f)
        print("[YOUTUBE] ✓ Credenciales guardadas")

    return build("youtube", "v3", credentials=creds)


def _build_description(song_data: dict) -> str:
    """Construye la descripción completa para YouTube."""
    base_desc = song_data.get("youtube_description", "")
    title = song_data.get("title", "")
    theme = song_data.get("theme", "")
    date_str = datetime.now().strftime("%d/%m/%Y")

    separator = "\n" + "─" * 50 + "\n"

    description = f"""{base_desc}

{separator}
🎵 {title}
📅 {date_str}
🙏 {theme}
{separator}
🎼 Generado con Inteligencia Artificial
🎹 Música: MusicGen (Meta AI)
🗣️ Voz: OpenAI TTS
✍️ Letras: Claude (Anthropic)
📹 Video: Python + MoviePy
{separator}
📌 Suscríbete para recibir música cristiana cada día
🔔 Activa las notificaciones para no perderte ningún video
❤️ Comparte esta música con quien necesita una bendición

#MúsicaCristiana #Adoración #Alabanza #Fe #Cristiano"""

    return description


def _save_upload_log(song_data: dict, video_url: str) -> None:
    """Guarda un registro de cada video subido."""
    log_path = os.path.join(OUTPUT_DIR, "upload_history.json")

    history = []
    if os.path.exists(log_path):
        with open(log_path, "r", encoding="utf-8") as f:
            history = json.load(f)

    history.append({
        "date": datetime.now().isoformat(),
        "title": song_data.get("title"),
        "theme": song_data.get("theme"),
        "url": video_url,
    })

    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)
