"""
SSH Service für Server-Operationen.
"""
import paramiko
import os
from django.conf import settings
from typing import Optional, Tuple


class SSHService:
    """Service für SSH-basierte Server-Operationen."""
    
    def __init__(self):
        """Initialisiert SSH-Client."""
        self.host = settings.SSH_HOST
        self.user = settings.SSH_USER
        self.port = settings.SSH_PORT
        self.key_path = settings.SSH_KEY_PATH
        self.client = None
    
    def connect(self) -> bool:
        """
        Stellt SSH-Verbindung zum Server her.
        
        Returns:
            True wenn Verbindung erfolgreich, sonst False
        """
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            # Verwende SSH-Key wenn vorhanden
            if self.key_path and os.path.exists(self.key_path):
                self.client.connect(
                    hostname=self.host,
                    port=self.port,
                    username=self.user,
                    key_filename=self.key_path,
                    timeout=10
                )
            else:
                # Fallback: Versuche ohne Key (für Tests)
                self.client.connect(
                    hostname=self.host,
                    port=self.port,
                    username=self.user,
                    timeout=10
                )
            return True
        except Exception as e:
            return False
    
    def execute_command(self, command: str) -> Tuple[bool, str, str]:
        """
        Führt einen Befehl auf dem Server aus.
        
        Returns:
            Tuple (success, stdout, stderr)
        """
        if not self.client:
            if not self.connect():
                return False, "", "SSH-Verbindung fehlgeschlagen"
        
        try:
            stdin, stdout, stderr = self.client.exec_command(command)
            exit_status = stdout.channel.recv_exit_status()
            stdout_text = stdout.read().decode('utf-8')
            stderr_text = stderr.read().decode('utf-8')
            
            return exit_status == 0, stdout_text, stderr_text
        except Exception as e:
            return False, "", str(e)
    
    def close(self):
        """Schließt SSH-Verbindung."""
        if self.client:
            self.client.close()
            self.client = None
    
    def __enter__(self):
        """Context Manager Entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context Manager Exit."""
        self.close()
    
    def upload_file(self, local_path: str, remote_path: str) -> Tuple[bool, str]:
        """
        Lädt eine Datei per SFTP auf den Server hoch.
        
        Args:
            local_path: Lokaler Dateipfad
            remote_path: Remote-Pfad auf dem Server
            
        Returns:
            Tuple (success, error_message)
        """
        if not self.client:
            if not self.connect():
                return False, "SSH-Verbindung fehlgeschlagen"
        
        try:
            sftp = self.client.open_sftp()
            sftp.put(local_path, remote_path)
            sftp.close()
            return True, ""
        except Exception as e:
            return False, str(e)
    
    def download_file(self, remote_path: str, local_path: str) -> Tuple[bool, str]:
        """
        Lädt eine Datei per SFTP vom Server herunter.
        
        Args:
            remote_path: Remote-Pfad auf dem Server
            local_path: Lokaler Zielpfad
            
        Returns:
            Tuple (success, error_message)
        """
        if not self.client:
            if not self.connect():
                return False, "SSH-Verbindung fehlgeschlagen"
        
        try:
            sftp = self.client.open_sftp()
            sftp.get(remote_path, local_path)
            sftp.close()
            return True, ""
        except Exception as e:
            return False, str(e)
