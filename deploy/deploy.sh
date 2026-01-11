#!/bin/bash
# Deployment-Skript für SSH-basiertes Deployment

set -e

# Farben für Output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Konfiguration aus .env laden
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | grep -v '^[[:space:]]*$' | sed 's/^[[:space:]]*//' | sed 's/[[:space:]]*$//' | xargs)
fi

SSH_HOST=${SSH_HOST:-46.62.173.242}
SSH_USER=${SSH_USER:-root}
SSH_PORT=${SSH_PORT:-22}
SSH_KEY_PATH=${SSH_KEY_PATH:-}

echo -e "${GREEN}=== GSMartsol Deployment ===${NC}"

# Prüfe ob SSH-Key vorhanden
if [ -z "$SSH_KEY_PATH" ] || [ ! -f "$SSH_KEY_PATH" ]; then
    echo -e "${RED}Fehler: SSH-Key nicht gefunden unter $SSH_KEY_PATH${NC}"
    exit 1
fi

# SSH-Optionen
SSH_OPTS="-i $SSH_KEY_PATH -p $SSH_PORT -o StrictHostKeyChecking=no"

echo -e "${YELLOW}Verbinde mit Server $SSH_USER@$SSH_HOST:$SSH_PORT...${NC}"

# Teste SSH-Verbindung
if ! ssh $SSH_OPTS $SSH_USER@$SSH_HOST "echo 'SSH-Verbindung erfolgreich'" > /dev/null 2>&1; then
    echo -e "${RED}Fehler: SSH-Verbindung fehlgeschlagen${NC}"
    exit 1
fi

echo -e "${GREEN}SSH-Verbindung erfolgreich${NC}"

# Prüfe Docker Installation
echo -e "${YELLOW}Prüfe Docker-Installation...${NC}"
if ! ssh $SSH_OPTS $SSH_USER@$SSH_HOST "docker --version" > /dev/null 2>&1; then
    echo -e "${YELLOW}Docker nicht gefunden. Installiere Docker...${NC}"
    ssh $SSH_OPTS $SSH_USER@$SSH_HOST << 'EOF'
        curl -fsSL https://get.docker.com -o get-docker.sh
        sh get-docker.sh
        systemctl enable docker
        systemctl start docker
        rm get-docker.sh
EOF
fi

# Prüfe Docker Compose
echo -e "${YELLOW}Prüfe Docker Compose...${NC}"
if ! ssh $SSH_OPTS $SSH_USER@$SSH_HOST "docker compose version" > /dev/null 2>&1; then
    echo -e "${YELLOW}Docker Compose nicht gefunden. Installiere Docker Compose...${NC}"
    ssh $SSH_OPTS $SSH_USER@$SSH_HOST << 'EOF'
        apt-get update
        apt-get install -y docker-compose-plugin
EOF
fi

# Prüfe Nginx
echo -e "${YELLOW}Prüfe Nginx...${NC}"
if ! ssh $SSH_OPTS $SSH_USER@$SSH_HOST "nginx -v" > /dev/null 2>&1; then
    echo -e "${YELLOW}Nginx nicht gefunden. Installiere Nginx...${NC}"
    ssh $SSH_OPTS $SSH_USER@$SSH_HOST << 'EOF'
        apt-get update
        apt-get install -y nginx
        systemctl enable nginx
        systemctl start nginx
EOF
fi

# Erstelle Projekt-Verzeichnis auf Server
echo -e "${YELLOW}Erstelle Projekt-Verzeichnis...${NC}"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "mkdir -p /opt/gsmartsol"

# Kopiere Projekt-Dateien
echo -e "${YELLOW}Kopiere Projekt-Dateien...${NC}"
tar --exclude='.git' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.env' \
    --exclude='venv' \
    --exclude='env' \
    --exclude='node_modules' \
    -czf - . | ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && tar -xzf -"

# Kopiere .env separat (falls vorhanden)
if [ -f .env ]; then
    echo -e "${YELLOW}Kopiere .env-Datei...${NC}"
    cat .env | ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cat > /opt/gsmartsol/.env"
fi

# Führe Deployment auf Server aus
echo -e "${YELLOW}Führe Deployment auf Server aus...${NC}"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST << 'ENDSSH'
    set -e
    cd /opt/gsmartsol
    
    echo "Baue Docker Images..."
    docker compose build
    
    echo "Erstelle Migrationen..."
    docker compose run --rm web python manage.py makemigrations || echo "Keine neuen Migrationen"
    
    echo "Führe Migrationen aus..."
    docker compose run --rm web python manage.py migrate
    
    echo "Sammle Static Files..."
    docker compose run --rm web python manage.py collectstatic --noinput
    
    echo "Stoppe alte Container..."
    docker compose down || true
    
    echo "Starte Container..."
    docker compose up -d
    
    echo "Warte auf Container..."
    sleep 5
    
    echo "Prüfe Container-Status..."
    docker compose ps
    
    echo "Prüfe Logs..."
    docker compose logs --tail=20 web
ENDSSH

echo -e "${GREEN}=== Deployment abgeschlossen ===${NC}"
