"""
Creador de video de letras cristianas usando MoviePy y Pillow.
Genera un video profesional con texto animado sobre fondo gradiente.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import (
    ImageClip, TextClip, AudioFileClip, CompositeAudioClip,
    CompositeVideoClip, concatenate_videoclips, VideoFileClip
)
from moviepy.audio.fx.all import audio_fadein, audio_fadeout, volumex
from config import VIDEO_WIDTH, VIDEO_HEIGHT, VIDEO_FPS, OUTPUT_DIR, MUSIC_DURATION


# Paleta de colores cristiana (azul profundo / dorado / morado)
THEMES_COLORS = [
    # (fondo_top, fondo_bottom, texto, acento)
    ((15, 25, 60), (40, 15, 80), (255, 235, 180), (200, 160, 80)),    # Azul/Morado + Dorado
    ((10, 40, 20), (20, 70, 30), (255, 245, 210), (180, 220, 130)),    # Verde oscuro + Crema
    ((50, 15, 15), (80, 25, 25), (255, 240, 200), (220, 150, 80)),     # Rojo oscuro + Dorado
    ((20, 20, 60), (10, 10, 40), (200, 220, 255), (100, 150, 255)),    # Azul marino + Celeste
]


def create_video(song_data: dict, music_path: str, voice_path: str,
                 output_filename: str = "video.mp4") -> str:
    """
    Crea el video completo con letras animadas, música y voz.

    Args:
        song_data: Dict de la canción (título, secciones, etc.)
        music_path: Ruta al MP3 de música instrumental
        voice_path: Ruta al MP3 de voz/narración
        output_filename: Nombre del archivo de video de salida

    Returns:
        Ruta al video MP4 generado
    """
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    theme_colors = _pick_theme()
    total_duration = MUSIC_DURATION

    print(f"[VIDEO] Creando video de {total_duration}s...")

    # Construir lista de clips de texto
    clips = _build_clips(song_data, total_duration, theme_colors)

    # Combinar clips de video
    final_video = CompositeVideoClip(clips, size=(VIDEO_WIDTH, VIDEO_HEIGHT))
    final_video = final_video.set_duration(total_duration)

    # Cargar y mezclar audio
    audio = _mix_audio(music_path, voice_path, total_duration)
    final_video = final_video.set_audio(audio)

    # Exportar
    print(f"[VIDEO] Exportando video... (puede tardar varios minutos)")
    final_video.write_videofile(
        output_path,
        fps=VIDEO_FPS,
        codec="libx264",
        audio_codec="aac",
        bitrate="4000k",
        audio_bitrate="192k",
        preset="medium",
        threads=4,
        logger=None,
    )

    print(f"[VIDEO] ✓ Video guardado en: {output_path}")
    return output_path


def _pick_theme() -> tuple:
    """Elige un tema de colores aleatorio."""
    import random
    return random.choice(THEMES_COLORS)


def _build_clips(song_data: dict, total_duration: float, theme_colors: tuple) -> list:
    """Construye todos los clips de video (fondo + textos)."""
    bg_top, bg_bottom, text_color, accent_color = theme_colors

    # 1. Fondo gradiente (toda la duración)
    bg_array = _create_gradient(VIDEO_WIDTH, VIDEO_HEIGHT, bg_top, bg_bottom)
    bg_clip = (ImageClip(bg_array)
               .set_duration(total_duration)
               .set_pos("center"))

    # 2. Cruz decorativa sutil al fondo
    cross_array = _create_cross_overlay(VIDEO_WIDTH, VIDEO_HEIGHT, accent_color)
    cross_clip = (ImageClip(cross_array)
                  .set_duration(total_duration)
                  .set_opacity(0.15)
                  .set_pos("center"))

    clips = [bg_clip, cross_clip]

    # 3. Calcular timing de secciones
    sections = song_data.get("sections", [])
    section_timings = _calculate_timings(sections, total_duration)

    # 4. Clip de título (primeros 5 segundos)
    title = song_data.get("title", "")
    title_clip = _create_text_clip(
        title, duration=5.0,
        fontsize=72, color=_rgb_to_hex(accent_color),
        position=("center", "center"),
        start_time=0
    )
    clips.append(title_clip)

    # 5. Clips de letras por sección
    for section, (start, duration) in zip(sections, section_timings):
        section_clips = _create_section_clips(
            section, start, duration, text_color, accent_color
        )
        clips.extend(section_clips)

    # 6. Clip final (últimos 4 segundos)
    end_text = f"✝  {title}  ✝"
    end_clip = _create_text_clip(
        end_text, duration=4.0,
        fontsize=48, color=_rgb_to_hex(accent_color),
        position=("center", "center"),
        start_time=total_duration - 4.0
    )
    clips.append(end_clip)

    return clips


def _calculate_timings(sections: list, total_duration: float) -> list[tuple]:
    """
    Calcula start_time y duration de cada sección.
    Distribuye el tiempo equitativamente, dejando 5s para título y 4s para final.
    """
    usable_duration = total_duration - 5.0 - 4.0  # sin título ni final
    if not sections:
        return []

    per_section = usable_duration / len(sections)
    timings = []
    for i in range(len(sections)):
        start = 5.0 + i * per_section
        timings.append((start, per_section))

    return timings


def _create_section_clips(section: dict, start_time: float, duration: float,
                          text_color: tuple, accent_color: tuple) -> list:
    """Crea los clips de texto para una sección (verso, coro, puente)."""
    clips = []
    lines = section.get("lines", [])
    section_type = section.get("type", "verse")

    # Etiqueta de sección
    if section_type == "chorus":
        label = "✦ CORO ✦"
        label_color = _rgb_to_hex(accent_color)
        label_size = 28
        text_size = 52
        text_col = _rgb_to_hex(accent_color)
    elif section_type == "bridge":
        label = "— PUENTE —"
        label_color = _rgb_to_hex(text_color)
        label_size = 24
        text_size = 46
        text_col = _rgb_to_hex(text_color)
    else:
        num = section.get("number", "")
        label = f"Verso {num}" if num else "Verso"
        label_color = _rgb_to_hex(text_color)
        label_size = 24
        text_size = 48
        text_col = _rgb_to_hex(text_color)

    # Etiqueta en la parte superior
    label_clip = _create_text_clip(
        label, duration=duration,
        fontsize=label_size, color=label_color,
        position=("center", VIDEO_HEIGHT * 0.25),
        start_time=start_time
    )
    clips.append(label_clip)

    # Mostrar todas las líneas juntas en el centro
    full_text = "\n".join(lines)
    text_clip = _create_text_clip(
        full_text, duration=duration,
        fontsize=text_size, color=text_col,
        position=("center", "center"),
        start_time=start_time,
        fade_duration=1.0
    )
    clips.append(text_clip)

    return clips


def _create_text_clip(text: str, duration: float, fontsize: int,
                      color: str, position, start_time: float,
                      fade_duration: float = 0.5) -> TextClip:
    """Crea un TextClip con fade in/out."""
    clip = (TextClip(
        text,
        fontsize=fontsize,
        color=color,
        font="DejaVu-Sans-Bold",
        method="caption",
        size=(VIDEO_WIDTH * 0.8, None),
        align="center",
        stroke_color="black",
        stroke_width=2,
    )
    .set_duration(duration)
    .set_start(start_time)
    .set_position(position)
    .crossfadein(fade_duration)
    .crossfadeout(fade_duration))

    return clip


def _create_gradient(width: int, height: int,
                     top_color: tuple, bottom_color: tuple) -> np.ndarray:
    """Crea un array numpy con gradiente vertical."""
    gradient = np.zeros((height, width, 3), dtype=np.uint8)
    for y in range(height):
        ratio = y / height
        r = int(top_color[0] * (1 - ratio) + bottom_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bottom_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bottom_color[2] * ratio)
        gradient[y, :] = [r, g, b]
    return gradient


def _create_cross_overlay(width: int, height: int, color: tuple) -> np.ndarray:
    """Crea una cruz decorativa sutil como overlay."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cx, cy = width // 2, height // 2
    arm_w = 20
    arm_h_length = height // 3
    arm_v_length = height // 2

    # Barra vertical
    draw.rectangle(
        [cx - arm_w // 2, cy - arm_v_length,
         cx + arm_w // 2, cy + arm_v_length],
        fill=(*color, 60)
    )
    # Barra horizontal
    draw.rectangle(
        [cx - arm_h_length, cy - arm_w // 2 - 40,
         cx + arm_h_length, cy + arm_w // 2 - 40],
        fill=(*color, 60)
    )

    return np.array(img)


def _mix_audio(music_path: str, voice_path: str, total_duration: float):
    """
    Mezcla la música de fondo con la voz.
    Música: volumen 30%, con fade in/out
    Voz: volumen 100%, con 3s de delay inicial
    """
    music = AudioFileClip(music_path)
    voice = AudioFileClip(voice_path)

    # Ajustar duraciones
    if music.duration < total_duration:
        # Loop de la música si es más corta
        from moviepy.audio.fx.all import audio_loop
        music = audio_loop(music, duration=total_duration)
    music = music.subclip(0, total_duration)

    # Volumen: música al fondo, voz principal
    music = music.fx(volumex, 0.25)
    music = music.fx(audio_fadein, 2.0)
    music = music.fx(audio_fadeout, 3.0)

    # La voz empieza 3 segundos después (durante el título)
    voice = voice.fx(volumex, 1.0)
    voice = voice.set_start(5.0)

    if voice.duration + 5.0 > total_duration:
        voice = voice.subclip(0, total_duration - 5.0)

    combined = CompositeAudioClip([music, voice])
    return combined


def _rgb_to_hex(rgb: tuple) -> str:
    """Convierte tupla RGB a string hexadecimal."""
    return "#{:02x}{:02x}{:02x}".format(*rgb)
