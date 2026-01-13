#!/bin/bash
# Script de instalação do Open Ping para macOS

echo "====================================="
echo "  Instalação do Open Ping (macOS)"
echo "====================================="
echo ""

# Verificar se estamos no macOS
if [[ "$OSTYPE" != "darwin"* ]]; then
    echo "❌ Este script é para macOS."
    echo "   Para Linux, use install_linux.sh"
    exit 1
fi

# Verificar se Python3 está instalado
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado!"
    echo ""
    echo "Por favor, instale Python3:"
    echo "1. Via Homebrew: brew install python3"
    echo "2. Ou baixe de: https://www.python.org/downloads/"
    exit 1
else
    echo "✓ Python3 encontrado: $(python3 --version)"
fi

# Verificar se tkinter está disponível
if ! python3 -c "import tkinter" &> /dev/null; then
    echo "❌ Tkinter não está disponível!"
    echo ""
    echo "O Tkinter geralmente vem com Python no macOS."
    echo "Se você instalou Python via Homebrew, reinstale com:"
    echo "  brew reinstall python-tk@3.11"
    exit 1
else
    echo "✓ Tkinter encontrado"
fi

# Verificar permissões de notificação
echo ""
echo "⚠️  IMPORTANTE: Permissões de Notificação"
echo ""
echo "Para receber notificações, você precisa:"
echo "1. Abrir 'Preferências do Sistema' > 'Notificações'"
echo "2. Encontrar 'Terminal' ou 'Script Editor' na lista"
echo "3. Ativar 'Permitir notificações'"
echo ""

# Tornar o script executável
chmod +x open_ping.py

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
echo "📝 Nota: Na primeira execução, o macOS pode"
echo "   pedir permissão para acessar a rede."
echo ""
