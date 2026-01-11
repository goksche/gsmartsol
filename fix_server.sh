#!/bin/bash
# Skript zum Beheben häufiger Server-Probleme

set -e

# Konfiguration aus .env laden
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

SSH_HOST=${SSH_HOST:-46.62.173.242}
SSH_USER=${SSH_USER:-root}
SSH_PORT=${SSH_PORT:-22}
SSH_KEY_PATH=${SSH_KEY_PATH:-}

SSH_OPTS="-i $SSH_KEY_PATH -p $SSH_PORT -o StrictHostKeyChecking=no"

echo "=== Server-Probleme beheben ==="
echo ""

echo "1. Stoppe Nginx auf Host-System (falls läuft)..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "systemctl stop nginx 2>&1 || service nginx stop 2>&1 || echo 'Nginx auf Host nicht aktiv'"
echo ""

echo "2. Prüfe ob Port 80 belegt ist..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "lsof -i :80 2>&1 || netstat -tuln | grep :80 || ss -tuln | grep :80 || echo 'Port 80 nicht belegt'"
echo ""

echo "3. Firewall-Regeln prüfen und Port 80 freigeben..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST << 'EOF'
    # UFW
    if command -v ufw > /dev/null 2>&1; then
        ufw allow 80/tcp 2>&1 || true
        ufw allow 443/tcp 2>&1 || true
        echo "UFW: Ports 80 und 443 erlaubt"
    fi
    
    # iptables
    if command -v iptables > /dev/null 2>&1; then
        iptables -I INPUT -p tcp --dport 80 -j ACCEPT 2>&1 || true
        iptables -I INPUT -p tcp --dport 443 -j ACCEPT 2>&1 || true
        echo "iptables: Ports 80 und 443 erlaubt"
    fi
EOF
echo ""

echo "4. Prüfe Container-Status..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose ps"
echo ""

echo "5. Starte Container neu (falls sie laufen)..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST << 'EOF'
    cd /opt/gsmartsol
    docker compose down
    sleep 2
    docker compose up -d
    sleep 5
EOF
echo ""

echo "6. Prüfe Container-Status nach Neustart..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose ps"
echo ""

echo "7. Prüfe Web-Container Logs..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose logs --tail=30 web"
echo ""

echo "8. Prüfe Nginx-Container Logs..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose logs --tail=30 nginx"
echo ""

echo "9. Teste Web-Container von innen..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose exec -T web curl -s -o /dev/null -w '%{http_code}' http://localhost:8000/admin/ || echo 'Fehler'"
echo ""

echo "10. Prüfe ob Nginx-Container auf Port 80 lauscht..."
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose exec -T nginx netstat -tuln | grep :80 || docker compose exec -T nginx ss -tuln | grep :80 || echo 'Port 80 nicht gefunden'"
echo ""

echo "=== Behebung abgeschlossen ==="
