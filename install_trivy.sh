#!/bin/bash
# Skript zur Installation von Trivy auf dem Server

set -e

# Konfiguration aus .env laden
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

SSH_HOST=${SSH_HOST:-46.62.173.242}
SSH_USER=${SSH_USER:-root}
SSH_PORT=${SSH_PORT:-22}
SSH_KEY_PATH=${SSH_KEY_PATH:-}

SSH_OPTS="-p $SSH_PORT -o StrictHostKeyChecking=no"
if [ -n "$SSH_KEY_PATH" ]; then
    SSH_OPTS="$SSH_OPTS -i $SSH_KEY_PATH"
fi

echo "=== Trivy Installation auf Server ==="
echo ""

echo "1. Prüfe ob Trivy bereits installiert ist..."
if ssh $SSH_OPTS $SSH_USER@$SSH_HOST "command -v trivy > /dev/null 2>&1"; then
    echo "Trivy ist bereits installiert."
    ssh $SSH_OPTS $SSH_USER@$SSH_HOST "trivy --version"
    exit 0
fi

echo "2. Installiere Trivy..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST << 'EOF'
    # Installiere Trivy über apt (Ubuntu/Debian)
    sudo apt-get update
    sudo apt-get install -y wget apt-transport-https gnupg lsb-release
    
    # Füge Aqua Security Repository hinzu
    wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | sudo apt-key add -
    echo "deb https://aquasecurity.github.io/trivy-repo/deb $(lsb_release -sc) main" | sudo tee /etc/apt/sources.list.d/trivy.list
    
    # Installiere Trivy
    sudo apt-get update
    sudo apt-get install -y trivy
    
    # Prüfe Installation
    trivy --version
    
    # Erstelle Cache-Verzeichnis
    sudo mkdir -p /tmp/trivy-cache
    sudo chmod 777 /tmp/trivy-cache
EOF

echo ""
echo "3. Prüfe Installation..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "trivy --version"

echo ""
echo "=== Trivy Installation abgeschlossen ==="
