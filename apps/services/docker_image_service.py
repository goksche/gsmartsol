"""
Docker Image Service für Image-Upload und Loading.
"""
import os
import tempfile
import json
from django.core.files.uploadedfile import UploadedFile
from django.conf import settings
from typing import Tuple, Optional, Dict
from apps.services.docker_service import DockerService
from apps.services.ssh_service import SSHService


class DockerImageService:
    """Service für Docker Image-Upload und -Loading."""
    
    MAX_FILE_SIZE = 471859200  # 450MB in Bytes
    TEMP_DIR = '/tmp'  # Temporäres Verzeichnis auf Server
    
    def __init__(self):
        """Initialisiert Docker Image Service."""
        self.docker_service = DockerService()
        self.ssh_service = SSHService()
    
    def validate_image_file(self, uploaded_file: UploadedFile) -> Tuple[bool, Optional[str]]:
        """
        Validiert eine hochgeladene Docker Image-Datei.
        
        Args:
            uploaded_file: Hochgeladene Datei
            
        Returns:
            Tuple (is_valid, error_message)
        """
        # Prüfe Dateigröße
        if uploaded_file.size > self.MAX_FILE_SIZE:
            return False, f"Datei zu groß (max. {self.MAX_FILE_SIZE / 1024 / 1024:.0f}MB)"
        
        # Prüfe Dateiname/Erweiterung (sollte .tar sein)
        filename = uploaded_file.name.lower()
        if not (filename.endswith('.tar') or filename.endswith('.tar.gz')):
            return False, "Datei muss ein tar-Archiv sein (.tar oder .tar.gz)"
        
        return True, None
    
    def upload_image_to_server(self, uploaded_file: UploadedFile, app_id: int) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Lädt ein Docker Image auf den Server hoch.
        
        Args:
            uploaded_file: Hochgeladene Datei
            app_id: ID der App
            
        Returns:
            Tuple (success, server_path, error_message)
        """
        # Generiere eindeutigen Dateinamen auf Server
        filename = f"docker_image_{app_id}_{uploaded_file.name}"
        server_path = os.path.join(self.TEMP_DIR, filename).replace('\\', '/')
        
        # Lade Datei in temporäres Verzeichnis lokal hoch (für SCP)
        # Da wir über SSH arbeiten, müssen wir die Datei zuerst lokal speichern
        # und dann per SCP hochladen
        
        # Alternative: Direktes Hochladen über SSH/stdin
        try:
            # Öffne SSH-Verbindung
            if not self.ssh_service.connect():
                return False, None, "SSH-Verbindung fehlgeschlagen"
            
            # Erstelle temporäre Datei lokal
            with tempfile.NamedTemporaryFile(delete=False, suffix='.tar') as tmp_file:
                # Schreibe hochgeladene Datei in temporäre Datei
                for chunk in uploaded_file.chunks():
                    tmp_file.write(chunk)
                tmp_file_path = tmp_file.name
            
            # Verwende SFTP zum Hochladen
            success, error_msg = self.ssh_service.upload_file(tmp_file_path, server_path)
            
            # Lösche temporäre Datei
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
            
            if success:
                return True, server_path, None
            else:
                return False, None, f"Fehler beim Hochladen: {error_msg}"
                
        except Exception as e:
            return False, None, f"Fehler: {str(e)}"
    
    def load_image_in_docker(self, image_file_path: str) -> Tuple[bool, Optional[str], Optional[str]]:
        """
        Lädt ein Docker Image in Docker ein (docker load).
        
        Args:
            image_file_path: Pfad zur tar-Datei auf dem Server
            
        Returns:
            Tuple (success, image_name, error_message)
            image_name: Name des geladenen Images (z.B. 'myapp:latest')
        """
        # Führe docker load auf dem Server aus
        load_cmd = f"docker load -i {image_file_path}"
        success, stdout, stderr = self.ssh_service.execute_command(load_cmd)
        
        if not success:
            return False, None, f"docker load fehlgeschlagen: {stderr}"
        
        # Parse Output um Image-Name zu extrahieren
        # Format: "Loaded image: myapp:latest"
        image_name = None
        for line in stdout.split('\n'):
            if 'Loaded image:' in line:
                image_name = line.split('Loaded image:')[1].strip()
                break
        
        if not image_name:
            # Fallback: Versuche Image-Name aus stdout zu extrahieren
            return False, None, "Konnte Image-Name nicht aus docker load Output extrahieren"
        
        return True, image_name, None
    
    def delete_image_file(self, image_file_path: str) -> bool:
        """
        Löscht eine Image-Datei vom Server.
        
        Args:
            image_file_path: Pfad zur Datei auf dem Server
            
        Returns:
            True wenn erfolgreich, sonst False
        """
        delete_cmd = f"rm -f {image_file_path}"
        success, _, _ = self.ssh_service.execute_command(delete_cmd)
        return success
    
    def get_image_labels(self, image_name: str) -> Dict:
        """
        Gibt Docker Labels eines Images zurück.
        
        Args:
            image_name: Name des Docker Images
            
        Returns:
            Dictionary mit Labels
        """
        inspect_cmd = f"docker inspect {image_name} --format '{{{{json .Config.Labels}}}}'"
        success, stdout, stderr = self.ssh_service.execute_command(inspect_cmd)
        
        if not success:
            return {}
        
        try:
            labels = json.loads(stdout) if stdout else {}
            return labels
        except json.JSONDecodeError:
            return {}
