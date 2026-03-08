"""
Pipeline principal: genera letras → música → voz → video → sube a YouTube.
Puede ejecutarse manualmente o desde el scheduler diario.
"""
import os
import sys
import shutil
import traceback
from datetime import datetime
from config import get_random_theme, OUTPUT_DIR
from generators.lyrics import generate_lyrics
from generators.music import generate_music
from generators.voice import generate_voice
from generators.video import create_video
from uploader.youtube import upload_to_youtube


def run_pipeline(theme: str = None, skip_upload: bool = False) -> dict:
    """
    Ejecuta el pipeline completo de generación y subida.

    Args:
        theme: Tema de la canción. Si es None, elige uno aleatorio.
        skip_upload: Si True, no sube a YouTube (útil para pruebas)

    Returns:
        Dict con el resultado del pipeline
    """
    start_time = datetime.now()
    session_id = start_time.strftime("%Y%m%d_%H%M%S")

    if theme is None:
        theme = get_random_theme()

    print(f"\n{'='*60}")
    print(f"  PIPELINE MÚSICA CRISTIANA")
    print(f"  Sesión: {session_id}")
    print(f"  Tema: {theme}")
    print(f"{'='*60}\n")

    # Nombres de archivos para esta sesión
    music_file = f"music_{session_id}.mp3"
    voice_file = f"voice_{session_id}.mp3"
    video_file = f"video_{session_id}.mp4"

    result = {
        "session_id": session_id,
        "theme": theme,
        "success": False,
        "song_title": None,
        "video_path": None,
        "youtube_url": None,
        "error": None,
        "duration_seconds": 0,
    }

    try:
        # PASO 1: Generar letras con Claude
        print("\n[PASO 1/5] Generando letras...")
        song_data = generate_lyrics(theme)
        result["song_title"] = song_data["title"]

        # PASO 2: Generar música instrumental
        print("\n[PASO 2/5] Generando música instrumental...")
        music_path = generate_music(
            music_prompt=song_data["music_prompt"],
            output_filename=music_file
        )

        # PASO 3: Generar narración/voz
        print("\n[PASO 3/5] Generando voz...")
        voice_path = generate_voice(
            song_data=song_data,
            output_filename=voice_file
        )

        # PASO 4: Crear video con letras animadas
        print("\n[PASO 4/5] Creando video...")
        video_path = create_video(
            song_data=song_data,
            music_path=music_path,
            voice_path=voice_path,
            output_filename=video_file
        )
        result["video_path"] = video_path

        # PASO 5: Subir a YouTube
        if not skip_upload:
            print("\n[PASO 5/5] Subiendo a YouTube...")
            youtube_url = upload_to_youtube(video_path, song_data)
            result["youtube_url"] = youtube_url
        else:
            print("\n[PASO 5/5] Subida a YouTube OMITIDA (--skip-upload)")

        result["success"] = True

    except Exception as e:
        result["error"] = str(e)
        print(f"\n[ERROR] Pipeline falló: {e}")
        traceback.print_exc()

    finally:
        # Calcular duración total
        elapsed = (datetime.now() - start_time).total_seconds()
        result["duration_seconds"] = int(elapsed)

        # Mostrar resumen
        _print_summary(result)

    return result


def _print_summary(result: dict) -> None:
    """Imprime el resumen del pipeline."""
    print(f"\n{'='*60}")
    print("  RESUMEN")
    print(f"{'='*60}")
    print(f"  Estado:    {'✅ Éxito' if result['success'] else '❌ Error'}")
    print(f"  Canción:   {result.get('song_title', 'N/A')}")
    print(f"  Tema:      {result['theme']}")
    print(f"  Duración:  {result['duration_seconds']}s")

    if result.get("youtube_url"):
        print(f"  YouTube:   {result['youtube_url']}")
    if result.get("video_path"):
        print(f"  Video:     {result['video_path']}")
    if result.get("error"):
        print(f"  Error:     {result['error']}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Generador automático de música cristiana para YouTube"
    )
    parser.add_argument(
        "--theme", "-t",
        type=str,
        default=None,
        help="Tema de la canción (ej: 'adoracion', 'fe', 'esperanza')"
    )
    parser.add_argument(
        "--skip-upload",
        action="store_true",
        help="Generar el video pero no subirlo a YouTube"
    )
    args = parser.parse_args()

    result = run_pipeline(
        theme=args.theme,
        skip_upload=args.skip_upload
    )

    sys.exit(0 if result["success"] else 1)
