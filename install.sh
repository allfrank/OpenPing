#!/bin/bash
# Script de instalação universal do Open Ping
# Detecta automaticamente o sistema operacional e executa o instalador apropriado

echo "====================================="
echo "  Open Ping - Instalador Universal"
echo "====================================="
echo ""

# Detectar sistema operacional
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "🐧 Sistema Linux detectado"
    echo ""
    
    if [ -f "install_linux.sh" ]; then
        bash install_linux.sh
    else
        echo "❌ Arquivo install_linux.sh não encontrado!"
        exit 1
    fi
    
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "🍎 Sistema macOS detectado"
    echo ""
    
    if [ -f "install_macos.sh" ]; then
        bash install_macos.sh
    else
        echo "❌ Arquivo install_macos.sh não encontrado!"
        exit 1
    fi
    
elif [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    echo "🪟 Sistema Windows detectado"
    echo ""
    echo "⚠️  O Open Ping foi desenvolvido para Linux e macOS."
    echo "   Para Windows, considere usar WSL (Windows Subsystem for Linux)"
    echo "   ou executar em uma máquina virtual Linux."
    exit 1
    
else
    echo "❌ Sistema operacional não suportado: $OSTYPE"
    echo ""
    echo "Sistemas suportados:"
    echo "  - Linux (Ubuntu, Debian, Zorin OS, etc)"
    echo "  - macOS"
    exit 1
fi
