#!/bin/bash
# Script de instalación y configuración inicial

set -e

echo "=============================================="
echo "  SETUP: Música Cristiana Automática"
echo "=============================================="

# 1. Verificar Python 3.10+
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python: $python_version"

# 2. Instalar dependencias del sistema
echo ""
echo "[1/4] Instalando dependencias del sistema..."
if command -v apt-get &> /dev/null; then
    sudo apt-get update -q
    sudo apt-get install -y -q ffmpeg fonts-dejavu-core python3-pip python3-venv
elif command -v brew &> /dev/null; then
    brew install ffmpeg
fi
echo "✓ FFmpeg instalado"

# 3. Crear entorno virtual e instalar paquetes Python
echo ""
echo "[2/4] Creando entorno virtual de Python..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "✓ Dependencias Python instaladas"

# 4. Copiar .env si no existe
echo ""
echo "[3/4] Configurando variables de entorno..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Archivo .env creado desde .env.example"
    echo "  ⚠️  EDITA el archivo .env con tus API keys"
else
    echo "✓ Archivo .env ya existe"
fi

# 5. Instrucciones finales
echo ""
echo "[4/4] Instrucciones finales:"
echo "=============================================="
echo ""
echo "1. Edita el archivo .env con tus API keys:"
echo "   nano .env"
echo ""
echo "2. Configura YouTube API:"
echo "   - Ve a https://console.cloud.google.com/"
echo "   - Crea un proyecto nuevo"
echo "   - Activa 'YouTube Data API v3'"
echo "   - Crea credenciales OAuth 2.0 (tipo: Desktop App)"
echo "   - Descarga client_secrets.json en esta carpeta"
echo ""
echo "3. Prueba el pipeline (sin subir a YouTube):"
echo "   source venv/bin/activate"
echo "   python main.py --skip-upload --theme adoracion"
echo ""
echo "4. Primera subida a YouTube (abrirá el navegador):"
echo "   python main.py --theme fe"
echo ""
echo "5. Iniciar el scheduler diario:"
echo "   python scheduler.py --time 08:00"
echo ""
echo "6. O configurar como servicio systemd (opcional):"
echo "   sudo cp christian-music.service /etc/systemd/system/"
echo "   sudo systemctl enable christian-music"
echo "   sudo systemctl start christian-music"
echo ""
echo "=============================================="
echo "✅ Setup completado"
echo "=============================================="
