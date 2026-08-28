#!/usr/bin/env bash

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MEMORY_DIR="$PROJECT_DIR/memory"
CONFIG_DIR="$PROJECT_DIR/config"

echo
echo "=========================================="
echo "              J I N X"
echo "          Installation Script"
echo "=========================================="
echo

# ------------------------------------------------------------
# Check operating system
# ------------------------------------------------------------

if [ "$(uname -s)" != "Linux" ]; then
    echo "[!] JINX currently expects a Linux environment."
    exit 1
fi

echo "[+] Linux detected."

# ------------------------------------------------------------
# Check Python
# ------------------------------------------------------------

if ! command -v python3 >/dev/null 2>&1; then
    echo "[!] Python 3 is not installed."
    echo
    echo "Install it with:"
    echo
    echo "    sudo apt update"
    echo "    sudo apt install python3 python3-pip -y"
    echo
    exit 1
fi

PYTHON_VERSION="$(python3 --version)"
echo "[+] $PYTHON_VERSION detected."

# ------------------------------------------------------------
# Check pip
# ------------------------------------------------------------

if ! python3 -m pip --version >/dev/null 2>&1; then
    echo "[!] pip is not available."
    echo
    echo "Install it with:"
    echo
    echo "    sudo apt install python3-pip -y"
    echo
    exit 1
fi

echo "[+] pip detected."

# ------------------------------------------------------------
# Create private runtime files
# ------------------------------------------------------------

mkdir -p "$MEMORY_DIR"
mkdir -p "$CONFIG_DIR"

if [ ! -f "$MEMORY_DIR/memory.json" ]; then
    cat > "$MEMORY_DIR/memory.json" <<'EOF'
{
    "memories": []
}
EOF

    echo "[+] Created private memory database."
fi

if [ ! -f "$MEMORY_DIR/conversation.json" ]; then
    cat > "$MEMORY_DIR/conversation.json" <<'EOF'
{
    "messages": [],
    "state": {}
}
EOF

    echo "[+] Created private conversation database."
fi

# ------------------------------------------------------------
# Create local configuration if missing
# ------------------------------------------------------------

if [ ! -f "$CONFIG_DIR/config.json" ]; then
    cat > "$CONFIG_DIR/config.json" <<'EOF'
{
    "model": "tinyllama",
    "ollama_url": "http://localhost:11434/api/chat"
}
EOF

    echo "[+] Created local configuration."
fi

# ------------------------------------------------------------
# Check Ollama
# ------------------------------------------------------------

if command -v ollama >/dev/null 2>&1; then

    echo "[+] Ollama detected."

else

    echo
    echo "[!] Ollama is not installed."
    echo
    echo "JINX uses Ollama for its local AI model."
    echo
    read -r -p "Install Ollama now? [Y/n] " INSTALL_OLLAMA

    INSTALL_OLLAMA="${INSTALL_OLLAMA:-Y}"

    if [[ "$INSTALL_OLLAMA" =~ ^[Yy]$ ]]; then

        echo
        echo "[+] Installing Ollama..."

        if ! command -v curl >/dev/null 2>&1; then

            echo "[+] curl is required."

            sudo apt update

            sudo apt install curl -y

        fi

        curl -fsSL https://ollama.com/install.sh | sh

        if ! command -v ollama >/dev/null 2>&1; then

            echo
            echo "[!] Ollama installation did not complete successfully."
            echo
            echo "Install it manually from:"
            echo "https://ollama.com/download/linux"
            exit 1
        fi

        echo "[+] Ollama installed."

    else

        echo
        echo "[!] Ollama is required by JINX."
        echo "    Install Ollama and run this installer again."
        exit 1

    fi
fi

# ------------------------------------------------------------
# Start Ollama if it isn't already running
# ------------------------------------------------------------

if curl -s --max-time 2 http://localhost:11434/api/tags >/dev/null 2>&1; then

    echo "[+] Ollama server is already running."

else

    echo "[+] Starting Ollama server..."

    nohup ollama serve \
        >/tmp/jinx-ollama.log 2>&1 &

    OLLAMA_PID=$!

    sleep 2

    if curl -s --max-time 3 \
        http://localhost:11434/api/tags \
        >/dev/null 2>&1; then

        echo "[+] Ollama server started."

    else

        echo
        echo "[!] Could not start Ollama automatically."
        echo
        echo "Try manually:"
        echo
        echo "    ollama serve"
        echo
        echo "Then rerun:"
        echo
        echo "    ./install.sh"
        echo

        exit 1

    fi
fi

# ------------------------------------------------------------
# Check TinyLlama
# ------------------------------------------------------------

echo
echo "[+] Checking TinyLlama..."

if ollama list | awk '{print $1}' | grep -qx "tinyllama"; then

    echo "[+] TinyLlama is already installed."

else

    echo "[+] TinyLlama is not installed."
    echo "[+] Downloading TinyLlama..."

    ollama pull tinyllama

    echo "[+] TinyLlama installed."
fi

# ------------------------------------------------------------
# Validate Python files
# ------------------------------------------------------------

echo
echo "[+] Checking JINX Python files..."

if python3 -m py_compile \
    "$PROJECT_DIR/main.py" \
    "$PROJECT_DIR/ai/"*.py \
    "$PROJECT_DIR/memory/"*.py \
    "$PROJECT_DIR/tools/"*.py
then

    echo "[+] Python validation passed."

else

    echo
    echo "[!] Python validation failed."
    exit 1
fi

# ------------------------------------------------------------
# Make launcher executable
# ------------------------------------------------------------

chmod +x "$PROJECT_DIR/main.py"

# ------------------------------------------------------------
# Installation complete
# ------------------------------------------------------------

echo
echo "=========================================="
echo "          JINX INSTALLATION DONE"
echo "=========================================="
echo
echo "Start JINX with:"
echo
echo "    python3 main.py"
echo
echo "Ollama model:"
echo
echo "    tinyllama"
echo
echo "Project:"
echo
echo "    $PROJECT_DIR"
echo
echo "=========================================="
echo
