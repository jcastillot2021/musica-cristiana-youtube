"""
Generador de música instrumental usando Replicate (MusicGen de Meta).
"""
import os
import time
import requests
import replicate
from config import REPLICATE_API_TOKEN, MUSIC_DURATION, OUTPUT_DIR


def generate_music(music_prompt: str, output_filename: str = "music.mp3") -> str:
    """
    Genera música instrumental cristiana con MusicGen via Replicate.

    Args:
        music_prompt: Descripción en inglés del estilo musical
        output_filename: Nombre del archivo de salida

    Returns:
        Ruta al archivo MP3 generado
    """
    os.environ["REPLICATE_API_TOKEN"] = REPLICATE_API_TOKEN
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    # Enriquecer el prompt con elementos cristianos
    enhanced_prompt = (
        f"{music_prompt}, christian worship music, "
        f"no vocals, instrumental only, high quality, professional recording"
    )

    print(f"[MÚSICA] Generando música instrumental ({MUSIC_DURATION}s)...")
    print(f"[MÚSICA] Prompt: {enhanced_prompt}")

    # Usar MusicGen de Meta via Replicate
    # Modelo: meta/musicgen con versión stereo-large
    output = replicate.run(
        "meta/musicgen:671ac645ce5e552cc63a54a2bbff63fcf798043055d2dac5fc9e36a837eedcfb",
        input={
            "prompt": enhanced_prompt,
            "duration": min(MUSIC_DURATION, 300),  # MusicGen max 300s
            "model_version": "stereo-large",
            "output_format": "mp3",
            "normalization_strategy": "peak",
        }
    )

    # Descargar el audio generado
    audio_url = str(output)
    _download_file(audio_url, output_path)

    print(f"[MÚSICA] ✓ Música guardada en: {output_path}")
    return output_path


def _download_file(url: str, output_path: str, max_retries: int = 3) -> None:
    """Descarga un archivo desde una URL con reintentos."""
    for attempt in range(max_retries):
        try:
            response = requests.get(url, stream=True, timeout=120)
            response.raise_for_status()
            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return
        except requests.RequestException as e:
            if attempt < max_retries - 1:
                wait = 2 ** attempt
                print(f"[MÚSICA] Reintento {attempt + 1} en {wait}s... ({e})")
                time.sleep(wait)
            else:
                raise RuntimeError(f"No se pudo descargar el audio: {e}") from e
