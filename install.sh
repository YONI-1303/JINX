#!/usr/bin/env bash

set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MEMORY_DIR="$PROJECT_DIR/memory"
CONFIG_DIR="$PROJECT_DIR/config"
BIN_DIR="$HOME/.local/bin"
VENV_DIR="$PROJECT_DIR/.venv"
LAUNCHER="$BIN_DIR/jinx"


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

    echo "[!] JINX currently expects Linux."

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
    echo "    sudo apt install python3 python3-pip python3-venv -y"
    echo

    exit 1

fi


PYTHON_VERSION="$(python3 --version)"

echo "[+] $PYTHON_VERSION detected."


# ------------------------------------------------------------
# Check venv support
# ------------------------------------------------------------

if ! python3 -m venv --help >/dev/null 2>&1; then

    echo "[!] Python venv support is missing."

    echo
    echo "Install it with:"
    echo
    echo "    sudo apt install python3-venv -y"
    echo

    exit 1

fi


# ------------------------------------------------------------
# Create virtual environment
# ------------------------------------------------------------

if [ ! -d "$VENV_DIR" ]; then

    echo "[+] Creating JINX virtual environment..."

    python3 -m venv "$VENV_DIR"

else

    echo "[+] JINX virtual environment already exists."

fi


PYTHON="$VENV_DIR/bin/python"
PIP="$VENV_DIR/bin/pip"


# ------------------------------------------------------------
# Upgrade pip
# ------------------------------------------------------------

echo "[+] Checking pip..."

"$PYTHON" -m pip install --upgrade pip


# ------------------------------------------------------------
# Create private runtime directories
# ------------------------------------------------------------

mkdir -p "$MEMORY_DIR"
mkdir -p "$CONFIG_DIR"


# ------------------------------------------------------------
# Create private memory
# ------------------------------------------------------------

if [ ! -f "$MEMORY_DIR/memory.json" ]; then

    cat > "$MEMORY_DIR/memory.json" <<'EOF'
{
    "memories": []
}
EOF

    echo "[+] Created private memory database."

fi


# ------------------------------------------------------------
# Create private conversation state
# ------------------------------------------------------------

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
# Create local configuration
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

    read -r -p "Install Ollama now? [Y/n] " INSTALL_OLLAMA

    INSTALL_OLLAMA="${INSTALL_OLLAMA:-Y}"

    if [[ "$INSTALL_OLLAMA" =~ ^[Yy]$ ]]; then

        if ! command -v curl >/dev/null 2>&1; then

            echo "[+] Installing curl..."

            sudo apt update

            sudo apt install curl -y

        fi


        echo "[+] Installing Ollama..."

        curl -fsSL https://ollama.com/install.sh | sh


        if ! command -v ollama >/dev/null 2>&1; then

            echo "[!] Ollama installation failed."

            exit 1

        fi


        echo "[+] Ollama installed."

    else

        echo
        echo "[!] Ollama is required by JINX."
        echo

        exit 1

    fi

fi


# ------------------------------------------------------------
# Start Ollama
# ------------------------------------------------------------

if curl -s --max-time 2 \
    http://localhost:11434/api/tags \
    >/dev/null 2>&1; then

    echo "[+] Ollama server is already running."

else

    echo "[+] Starting Ollama server..."

    nohup ollama serve \
        >/tmp/jinx-ollama.log 2>&1 &

    sleep 3

    if curl -s --max-time 5 \
        http://localhost:11434/api/tags \
        >/dev/null 2>&1; then

        echo "[+] Ollama server started."

    else

        echo
        echo "[!] Could not start Ollama automatically."
        echo
        echo "Run:"
        echo
        echo "    ollama serve"
        echo

        exit 1

    fi

fi


# ------------------------------------------------------------
# Check model
# ------------------------------------------------------------

echo
echo "[+] Checking TinyLlama..."


if ollama list | awk '{print $1}' | grep -qx "tinyllama"; then

    echo "[+] TinyLlama already installed."

else

    echo "[+] TinyLlama is not installed."
    echo "[+] Downloading TinyLlama..."

    ollama pull tinyllama

    echo "[+] TinyLlama installed."

fi


# ------------------------------------------------------------
# Install Python dependencies
# ------------------------------------------------------------

echo
echo "[+] Installing JINX Python dependencies..."


"$PIP" install \
    faster-whisper \
    sounddevice \
    scipy \
    piper-tts


# ------------------------------------------------------------
# Check ALSA audio
# ------------------------------------------------------------

if ! command -v aplay >/dev/null 2>&1; then

    echo
    echo "[+] Installing ALSA utilities..."

    sudo apt update

    sudo apt install alsa-utils -y

fi


# ------------------------------------------------------------
# Create voices directory
# ------------------------------------------------------------

VOICE_DIR="$PROJECT_DIR/voices"

mkdir -p "$VOICE_DIR"


# ------------------------------------------------------------
# Download JINX voice model
# ------------------------------------------------------------

VOICE_MODEL="$VOICE_DIR/en_US-lessac-medium.onnx"
VOICE_CONFIG="$VOICE_DIR/en_US-lessac-medium.onnx.json"


if [ ! -f "$VOICE_MODEL" ]; then

    echo
    echo "[+] Downloading JINX voice model..."

    curl -L \
        -o "$VOICE_MODEL" \
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx?download=true"

else

    echo "[+] JINX voice model already exists."

fi


if [ ! -f "$VOICE_CONFIG" ]; then

    curl -L \
        -o "$VOICE_CONFIG" \
        "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json?download=true"

fi


# ------------------------------------------------------------
# Validate Python files
# ------------------------------------------------------------

echo
echo "[+] Checking JINX Python files..."


"$PYTHON" -m py_compile \
    "$PROJECT_DIR/main.py" \
    "$PROJECT_DIR/voice_mode.py" \
    "$PROJECT_DIR/ai/"*.py \
    "$PROJECT_DIR/memory/"*.py \
    "$PROJECT_DIR/tools/"*.py


echo "[+] Python validation passed."


# ------------------------------------------------------------
# Install JINX launcher
# ------------------------------------------------------------

mkdir -p "$BIN_DIR"


cat > "$LAUNCHER" <<EOF
#!/usr/bin/env bash

set -e

JINX_DIR="$PROJECT_DIR"

PYTHON="\$JINX_DIR/.venv/bin/python"

if [ ! -x "\$PYTHON" ]; then
    PYTHON="python3"
fi

exec "\$PYTHON" "\$JINX_DIR/main.py" "\$@"
EOF


chmod +x "$LAUNCHER"


echo
echo "[+] Installed launcher:"
echo
echo "    $LAUNCHER"


# ------------------------------------------------------------
# PATH check
# ------------------------------------------------------------

if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then

    echo
    echo "[!] $BIN_DIR is not currently in PATH."
    echo
    echo "Add this line to ~/.bashrc:"
    echo
    echo 'export PATH="$HOME/.local/bin:$PATH"'
    echo

fi


# ------------------------------------------------------------
# Final
# ------------------------------------------------------------

echo
echo "=========================================="
echo "          JINX INSTALLATION DONE"
echo "=========================================="
echo
echo "Start JINX with:"
echo
echo "    jinx"
echo
echo "Voice mode:"
echo
echo "    jinx voice"
echo
echo "=========================================="
echo
