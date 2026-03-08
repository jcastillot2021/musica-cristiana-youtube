"""
Generador de voz/narración de letras usando OpenAI TTS.
Genera una narración suave de las letras de la canción.
"""
import os
from openai import OpenAI
from config import OPENAI_API_KEY, OUTPUT_DIR


# Voces disponibles de OpenAI TTS
# onyx: voz masculina profunda y serena (ideal para adoración)
# nova: voz femenina cálida
# alloy: voz neutra y clara
VOICE_OPTIONS = {
    "masculina": "onyx",
    "femenina": "nova",
    "neutral": "alloy",
    "suave": "shimmer",
}


def generate_voice(song_data: dict, output_filename: str = "voice.mp3",
                   voice_type: str = "suave") -> str:
    """
    Genera narración de las letras de la canción con OpenAI TTS.

    Args:
        song_data: Dict con los datos de la canción (de generate_lyrics)
        output_filename: Nombre del archivo MP3 de salida
        voice_type: Tipo de voz ('masculina', 'femenina', 'neutral', 'suave')

    Returns:
        Ruta al archivo MP3 generado
    """
    client = OpenAI(api_key=OPENAI_API_KEY)
    output_path = os.path.join(OUTPUT_DIR, output_filename)

    # Construir el texto completo para narrar
    full_lyrics = _build_lyrics_text(song_data)

    voice = VOICE_OPTIONS.get(voice_type, "shimmer")
    print(f"[VOZ] Generando narración con voz '{voice}'...")
    print(f"[VOZ] Texto ({len(full_lyrics)} caracteres)")

    # OpenAI TTS tiene límite de 4096 caracteres por llamada
    # Si es más largo, dividimos y concatenamos
    if len(full_lyrics) <= 4096:
        _tts_single(client, full_lyrics, voice, output_path)
    else:
        _tts_chunked(client, full_lyrics, voice, output_path)

    print(f"[VOZ] ✓ Voz guardada en: {output_path}")
    return output_path


def _build_lyrics_text(song_data: dict) -> str:
    """Construye el texto completo de las letras para narrar."""
    lines = []
    title = song_data.get("title", "")
    lines.append(title)
    lines.append("")  # pausa

    seen_choruses = set()

    for section in song_data.get("sections", []):
        section_type = section.get("type", "")
        section_lines = section.get("lines", [])

        if section_type == "verse":
            num = section.get("number", "")
            lines.append(f"Verso {num}" if num else "Verso")
        elif section_type == "chorus":
            # Para el coro repetido, añadir indicación
            chorus_key = tuple(section_lines)
            if chorus_key in seen_choruses:
                lines.append("Coro")
            else:
                lines.append("Coro")
                seen_choruses.add(chorus_key)
        elif section_type == "bridge":
            lines.append("Puente")

        lines.extend(section_lines)
        lines.append("")  # pausa entre secciones

    return "\n".join(lines)


def _tts_single(client: OpenAI, text: str, voice: str, output_path: str) -> None:
    """Genera TTS para texto de hasta 4096 caracteres."""
    with client.audio.speech.with_streaming_response.create(
        model="tts-1-hd",
        voice=voice,
        input=text,
        speed=0.9,  # Ligeramente más lento para sonar más devocional
    ) as response:
        response.stream_to_file(output_path)


def _tts_chunked(client: OpenAI, text: str, voice: str, output_path: str) -> None:
    """Genera TTS para texto largo dividiéndolo en chunks y concatenando."""
    import tempfile
    from pydub import AudioSegment

    chunks = _split_text(text, max_chars=4000)
    audio_segments = []

    for i, chunk in enumerate(chunks):
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
            tmp_path = tmp.name

        with client.audio.speech.with_streaming_response.create(
            model="tts-1-hd",
            voice=voice,
            input=chunk,
            speed=0.9,
        ) as response:
            response.stream_to_file(tmp_path)

        audio_segments.append(AudioSegment.from_mp3(tmp_path))
        os.unlink(tmp_path)
        print(f"[VOZ] Chunk {i+1}/{len(chunks)} generado")

    # Concatenar todos los segmentos
    combined = audio_segments[0]
    for seg in audio_segments[1:]:
        combined += seg

    combined.export(output_path, format="mp3")


def _split_text(text: str, max_chars: int = 4000) -> list[str]:
    """Divide el texto en chunks respetando párrafos."""
    paragraphs = text.split("\n\n")
    chunks = []
    current_chunk = []
    current_len = 0

    for para in paragraphs:
        para_len = len(para) + 2  # +2 por "\n\n"
        if current_len + para_len > max_chars and current_chunk:
            chunks.append("\n\n".join(current_chunk))
            current_chunk = [para]
            current_len = para_len
        else:
            current_chunk.append(para)
            current_len += para_len

    if current_chunk:
        chunks.append("\n\n".join(current_chunk))

    return chunks
