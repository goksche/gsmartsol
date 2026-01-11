#!/bin/bash
# Skript zum Prüfen des Server-Status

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

echo "=== Server-Status prüfen ==="
echo ""

echo "1. Container-Status:"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose ps"
echo ""

echo "2. Web-Container Logs (letzte 30 Zeilen):"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose logs --tail=30 web"
echo ""

echo "3. Nginx-Container Logs (letzte 30 Zeilen):"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose logs --tail=30 nginx"
echo ""

echo "4. DB-Container Status:"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose ps db"
echo ""

echo "5. Nginx-Konfiguration auf Server prüfen:"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "docker exec gsmartsol-nginx nginx -t 2>&1 || echo 'Nginx-Container nicht gefunden'"
echo ""

echo "6. Ports prüfen (80, 443, 8000):"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "netstat -tuln | grep -E ':(80|443|8000)' || ss -tuln | grep -E ':(80|443|8000)' || echo 'Ports nicht gefunden'"
echo ""

echo "7. Firewall-Status:"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "ufw status 2>&1 || iptables -L -n | head -20 || echo 'Firewall-Info nicht verfügbar'"
echo ""

echo "8. Test: Web-Container von innen:"
ssh $SSH_OPTS $SSH_USER@$SSH_HOST "cd /opt/gsmartsol && docker compose exec -T web curl -s http://localhost:8000/admin/ || echo 'Web-Container nicht erreichbar'"
echo ""

echo "=== Prüfung abgeschlossen ==="
