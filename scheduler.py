"""
Scheduler diario: ejecuta el pipeline automáticamente cada día.
Uso: python scheduler.py
     python scheduler.py --time 08:00   (hora de publicación)
"""
import sys
import logging
import argparse
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from main import run_pipeline
from config import get_random_theme

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("scheduler.log"),
        logging.StreamHandler(sys.stdout),
    ]
)
logger = logging.getLogger(__name__)


def daily_job():
    """Tarea diaria: genera y sube un video cristiano."""
    logger.info("=" * 50)
    logger.info("INICIANDO TAREA DIARIA AUTOMÁTICA")
    logger.info("=" * 50)

    theme = get_random_theme()
    result = run_pipeline(theme=theme, skip_upload=False)

    if result["success"]:
        logger.info(f"✅ Tarea completada: '{result['song_title']}'")
        logger.info(f"   YouTube: {result.get('youtube_url', 'N/A')}")
    else:
        logger.error(f"❌ Tarea fallida: {result.get('error')}")


def main():
    parser = argparse.ArgumentParser(
        description="Scheduler diario para música cristiana en YouTube"
    )
    parser.add_argument(
        "--time", "-t",
        type=str,
        default="08:00",
        help="Hora de publicación diaria en formato HH:MM (por defecto: 08:00)"
    )
    parser.add_argument(
        "--run-now",
        action="store_true",
        help="Ejecutar inmediatamente además del schedule"
    )
    args = parser.parse_args()

    # Parsear hora
    try:
        hour, minute = args.time.split(":")
        hour, minute = int(hour), int(minute)
    except ValueError:
        logger.error(f"Formato de hora inválido: '{args.time}'. Use HH:MM")
        sys.exit(1)

    scheduler = BlockingScheduler(timezone="America/Bogota")

    # Tarea diaria
    scheduler.add_job(
        daily_job,
        trigger=CronTrigger(hour=hour, minute=minute),
        id="daily_christian_music",
        name="Generación diaria de música cristiana",
        replace_existing=True,
        misfire_grace_time=3600,  # Si perdió la hora, tiene 1h para ejecutarse
    )

    logger.info(f"📅 Scheduler iniciado")
    logger.info(f"⏰ Publicación diaria a las {hour:02d}:{minute:02d}")
    logger.info(f"🛑 Presiona Ctrl+C para detener")

    if args.run_now:
        logger.info("▶️  Ejecutando ahora (--run-now)...")
        daily_job()

    try:
        scheduler.start()
    except KeyboardInterrupt:
        logger.info("\n⏹️  Scheduler detenido por el usuario")
        scheduler.shutdown()


if __name__ == "__main__":
    main()
