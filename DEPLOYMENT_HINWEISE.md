# Deployment-Hinweise

## Problem: SSH-Key nicht gefunden

Das Deployment-Skript benötigt einen SSH-Key, um sich mit dem Server zu verbinden.

## Lösung

1. **SSH-Key erstellen (falls noch nicht vorhanden):**
   ```bash
   ssh-keygen -t rsa -b 4096 -C "deine-email@example.com"
   ```
   Speichere den Key z.B. unter: `C:\Users\dein-username\.ssh\id_rsa`

2. **SSH-Key auf Server kopieren:**
   ```bash
   ssh-copy-id -i C:\Users\dein-username\.ssh\id_rsa.pub root@46.62.173.242
   ```
   
   Oder manuell:
   ```bash
   type C:\Users\dein-username\.ssh\id_rsa.pub | ssh root@46.62.173.242 "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys"
   ```

3. **.env-Datei bearbeiten:**
   Öffne `.env` und setze den SSH_KEY_PATH:
   ```
   SSH_KEY_PATH=C:\Users\dein-username\.ssh\id_rsa
   ```

4. **SSH-Verbindung testen:**
   ```bash
   ssh -i C:\Users\dein-username\.ssh\id_rsa root@46.62.173.242 "echo 'SSH-Verbindung erfolgreich'"
   ```

5. **Deployment ausführen:**
   ```bash
   bash deploy/deploy.sh
   ```

## Alternative: Manuelles Deployment

Falls du den SSH-Key nicht automatisch verwenden möchtest, siehe DEPLOYMENT_ANLEITUNG.md, Option 3 (Manuell via SSH).
