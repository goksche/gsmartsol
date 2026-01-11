#!/bin/bash
# Skript zum Einrichten des SSH-Keys auf dem Server

# Konfiguration aus .env laden
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

SSH_HOST=${SSH_HOST:-46.62.173.242}
SSH_USER=${SSH_USER:-root}
SSH_PORT=${SSH_PORT:-22}

PUBLIC_KEY="ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAII4HamTVZeCGa+vFDxdfG/6mkeXFuP1o8O7Ii3yxTwOF goksc@G3S_Solutions"

echo "=== SSH-Key auf Server einrichten ==="
echo ""

echo "1. Kopiere öffentlichen SSH-Key auf Server..."
echo "$PUBLIC_KEY" | ssh -p $SSH_PORT $SSH_USER@$SSH_HOST "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys && echo 'SSH-Key erfolgreich hinzugefügt'"

echo ""
echo "2. Teste SSH-Verbindung..."
ssh -p $SSH_PORT $SSH_USER@$SSH_HOST "echo 'SSH-Verbindung erfolgreich!'"

echo ""
echo "=== SSH-Key Setup abgeschlossen ==="
