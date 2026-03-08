"""
Generador de letras cristianas usando Claude API.
"""
import json
import anthropic
from config import ANTHROPIC_API_KEY, LYRICS_LANGUAGE


def generate_lyrics(theme: str) -> dict:
    """
    Genera letras de canción cristiana con Claude.

    Retorna un dict con:
    - title: título de la canción
    - theme: tema/descripción
    - music_prompt: prompt para generar música
    - youtube_description: descripción para YouTube
    - youtube_tags: lista de tags
    - sections: lista de secciones de la canción
    """
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    prompt = f"""Eres un compositor de música cristiana contemporánea.
Crea una canción cristiana completa en {LYRICS_LANGUAGE} sobre el tema: "{theme}".

Devuelve ÚNICAMENTE un JSON válido con esta estructura exacta (sin texto adicional):
{{
  "title": "Título de la canción",
  "theme": "Descripción breve del tema (1-2 oraciones)",
  "music_prompt": "Descripción en inglés del estilo musical para generar la música instrumental. Ej: 'peaceful christian worship music with piano, strings and gentle guitar, uplifting and spiritual'",
  "youtube_description": "Descripción completa para YouTube (3-4 párrafos en {LYRICS_LANGUAGE}, incluye el tema, mensaje espiritual y letra completa)",
  "youtube_tags": ["tag1", "tag2", "tag3"],
  "sections": [
    {{
      "type": "verse",
      "number": 1,
      "lines": ["Línea 1 del verso", "Línea 2 del verso", "Línea 3 del verso", "Línea 4 del verso"]
    }},
    {{
      "type": "chorus",
      "lines": ["Línea 1 del coro", "Línea 2 del coro", "Línea 3 del coro", "Línea 4 del coro"]
    }},
    {{
      "type": "verse",
      "number": 2,
      "lines": ["Línea 1 del verso 2", "Línea 2 del verso 2", "Línea 3 del verso 2", "Línea 4 del verso 2"]
    }},
    {{
      "type": "chorus",
      "lines": ["Línea 1 del coro", "Línea 2 del coro", "Línea 3 del coro", "Línea 4 del coro"]
    }},
    {{
      "type": "bridge",
      "lines": ["Línea 1 del puente", "Línea 2 del puente", "Línea 3 del puente"]
    }},
    {{
      "type": "chorus",
      "lines": ["Línea 1 del coro", "Línea 2 del coro", "Línea 3 del coro", "Línea 4 del coro"]
    }}
  ]
}}

Reglas:
- Las letras deben ser poéticas, espirituales y edificantes
- Cada línea máximo 50 caracteres para que se vea bien en video
- El music_prompt SIEMPRE en inglés
- Los tags en {LYRICS_LANGUAGE} + algunos en inglés
- Incluye al menos 8-12 tags relevantes"""

    print(f"[LETRAS] Generando letras sobre: {theme}")

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=2000,
        thinking={"type": "adaptive"},
        messages=[{"role": "user", "content": prompt}]
    ) as stream:
        response = stream.get_final_message()

    # Extraer el texto de la respuesta
    text_content = ""
    for block in response.content:
        if block.type == "text":
            text_content = block.text
            break

    # Limpiar y parsear JSON
    text_content = text_content.strip()
    if text_content.startswith("```json"):
        text_content = text_content[7:]
    if text_content.startswith("```"):
        text_content = text_content[3:]
    if text_content.endswith("```"):
        text_content = text_content[:-3]
    text_content = text_content.strip()

    song_data = json.loads(text_content)
    print(f"[LETRAS] ✓ Canción generada: '{song_data['title']}'")
    return song_data
