# Deployment-Anleitung für Sprint 1 auf dem Server

## Voraussetzungen

1. **SSH-Key konfigurieren:**
   - Stelle sicher, dass dein SSH-Key in `.env` als `SSH_KEY_PATH` angegeben ist
   - Beispiel: `SSH_KEY_PATH=C:\Users\dein-username\.ssh\id_rsa`

2. **.env-Datei prüfen:**
   - Die `.env`-Datei sollte die korrekten Werte enthalten
   - Wichtig: `SSH_KEY_PATH` muss auf einen existierenden SSH-Key zeigen

## Deployment ausführen

### Option 1: Mit Git Bash (empfohlen für Windows)

```bash
cd c:\Cursor\gsmartsol
bash deploy/deploy.sh
```

### Option 2: Mit WSL (Windows Subsystem for Linux)

```bash
cd /mnt/c/Cursor/gsmartsol
bash deploy/deploy.sh
```

### Option 3: Manuell via SSH

Falls das Skript nicht funktioniert, können die Schritte manuell ausgeführt werden:

1. **SSH-Verbindung testen:**
   ```bash
   ssh -i <SSH_KEY_PATH> -p 22 root@46.62.173.242 "echo 'SSH-Verbindung erfolgreich'"
   ```

2. **Dateien auf Server kopieren:**
   ```bash
   rsync -avz -e "ssh -i <SSH_KEY_PATH> -p 22 -o StrictHostKeyChecking=no" \
       --exclude '.git' \
       --exclude '__pycache__' \
       --exclude '*.pyc' \
       --exclude '.env' \
       --exclude 'venv' \
       ./ root@46.62.173.242:/opt/gsmartsol/
   ```

3. **.env-Datei kopieren:**
   ```bash
   scp -i <SSH_KEY_PATH> -P 22 .env root@46.62.173.242:/opt/gsmartsol/.env
   ```

4. **Deployment auf Server ausführen:**
   ```bash
   ssh -i <SSH_KEY_PATH> -p 22 root@46.62.173.242 << 'EOF'
       cd /opt/gsmartsol
       docker compose build
       docker compose run --rm web python manage.py makemigrations
       docker compose run --rm web python manage.py migrate
       docker compose run --rm web python manage.py collectstatic --noinput
       docker compose down || true
       docker compose up -d
       docker compose ps
   EOF
   ```

## Nach dem Deployment

1. **Container-Status prüfen:**
   ```bash
   ssh -i <SSH_KEY_PATH> -p 22 root@46.62.173.242 "cd /opt/gsmartsol && docker compose ps"
   ```

2. **Logs prüfen:**
   ```bash
   ssh -i <SSH_KEY_PATH> -p 22 root@46.62.173.242 "cd /opt/gsmartsol && docker compose logs web"
   ```

3. **Homepage öffnen:**
   - http://46.62.173.242/
   - http://gsmartsol.ch/

4. **Admin-Interface öffnen:**
   - http://46.62.173.242/admin
   - http://gsmartsol.ch/admin

5. **Superuser erstellen:**
   ```bash
   ssh -i <SSH_KEY_PATH> -p 22 root@46.62.173.242 "cd /opt/gsmartsol && docker compose exec web python manage.py createsuperuser"
   ```

## Fehlerbehebung

### SSH-Verbindung schlägt fehl
- Prüfe ob SSH-Key vorhanden ist
- Prüfe ob SSH-Key-Pfad in `.env` korrekt ist
- Prüfe ob Server erreichbar ist: `ping 46.62.173.242`

### Docker-Befehle schlagen fehl
- Prüfe ob Docker auf Server installiert ist
- Prüfe ob Docker-Compose installiert ist
- Prüfe Container-Logs: `docker compose logs`

### Migrationen schlagen fehl
- Prüfe Datenbank-Verbindung in `.env`
- Prüfe ob PostgreSQL-Container läuft
- Manuell Migrationen prüfen: `docker compose exec web python manage.py showmigrations`
