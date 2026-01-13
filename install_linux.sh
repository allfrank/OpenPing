#!/bin/bash
# Script de instalação do Open Ping para Linux (Zorin OS, Ubuntu, Debian, etc)

echo "====================================="
echo "  Instalação do Open Ping (Linux)"
echo "====================================="
echo ""

# Verificar se estamos no Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "❌ Este script é para Linux."
    echo "   Para macOS, use install_macos.sh"
    exit 1
fi

# Verificar se Python3 está instalado
if ! command -v python3 &> /dev/null; then
    echo "Python3 não encontrado. Instalando..."
    sudo apt update
    sudo apt install -y python3 python3-tk
else
    echo "✓ Python3 encontrado"
fi

# Verificar se tkinter está instalado
if ! python3 -c "import tkinter" &> /dev/null; then
    echo "Instalando python3-tk..."
    sudo apt install -y python3-tk
else
    echo "✓ Tkinter encontrado"
fi

# Verificar se notify-send está disponível
if ! command -v notify-send &> /dev/null; then
    echo "Instalando libnotify-bin para notificações..."
    sudo apt install -y libnotify-bin
else
    echo "✓ notify-send encontrado"
fi

# Tornar o script executável
chmod +x open_ping.py

echo ""
echo "====================================="
echo "  Instalação concluída!"
echo "====================================="
echo ""
echo "Para executar o programa, use:"
echo "  ./open_ping.py"
echo ""
echo "Ou:"
echo "  python3 open_ping.py"
echo ""
