"""
Container Management Service.
Zentraler Service für Container Lifecycle Management, Nginx-Konfiguration und Isolation.
"""
import os
from typing import Tuple, Optional
from django.conf import settings
from django.utils import timezone
from apps.models import App
from apps.services.docker_service import DockerService
from apps.services.compose_generator import ComposeGenerator
from apps.services.nginx_config_generator import NginxConfigGenerator
from apps.services.ssh_service import SSHService


class ContainerManagementService:
    """Zentraler Service für Container-Management."""
    
    def __init__(self):
        """Initialisiert Services."""
        self.docker_service = DockerService()
        self.ssh_service = SSHService()
        self.compose_generator = ComposeGenerator()
        self.nginx_generator = NginxConfigGenerator()
    
    def start_container(self, app: App) -> Tuple[bool, str]:
        """
        Startet einen Container für eine App.
        
        Args:
            app: App-Instanz
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            # Prüfe ob Image vorhanden
            if not app.image_name:
                return False, "Kein Docker Image konfiguriert"
            
            # Setze Status auf "starting"
            app.status = 'starting'
            app.save(update_fields=['status'])
            
            # Erstelle Netzwerk falls nicht vorhanden
            network_name = app.docker_network or f"gsmartsol-network-{app.pk}"
            if not app.docker_network:
                app.docker_network = network_name
                app.save(update_fields=['docker_network'])
            
            success, error = self.docker_service.create_network(network_name)
            if not success and "existiert bereits" not in error:
                app.status = 'error'
                app.save(update_fields=['status'])
                return False, f"Netzwerk-Erstellung fehlgeschlagen: {error}"
            
            # Erstelle Volume falls nicht vorhanden
            volume_name = app.volume_name or f"gsmartsol-volume-{app.pk}"
            if not app.volume_name:
                app.volume_name = volume_name
                app.save(update_fields=['volume_name'])
            
            success, error = self.docker_service.create_volume(volume_name)
            if not success and "existiert bereits" not in error:
                app.status = 'error'
                app.save(update_fields=['status'])
                return False, f"Volume-Erstellung fehlgeschlagen: {error}"
            
            # Generiere Docker Compose Datei
            compose_content = self.compose_generator.generate_compose_content(app)
            compose_path = self.compose_generator.generate_compose_file_path(app)
            
            # Erstelle Verzeichnis auf Server
            app_dir = os.path.dirname(compose_path)
            success, stdout, stderr = self.ssh_service.execute_command(
                f"mkdir -p {app_dir}"
            )
            if not success:
                app.status = 'error'
                app.save(update_fields=['status'])
                return False, f"Verzeichnis-Erstellung fehlgeschlagen: {stderr}"
            
            # Schreibe Compose-Datei auf Server
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.yml', delete=False) as tmp_file:
                tmp_file.write(compose_content)
                tmp_file_path = tmp_file.name
            
            try:
                success, error = self.ssh_service.upload_file(tmp_file_path, compose_path)
                if not success:
                    app.status = 'error'
                    app.save(update_fields=['status'])
                    return False, f"Compose-Datei-Upload fehlgeschlagen: {error}"
            finally:
                os.unlink(tmp_file_path)
            
            # Starte Container mit docker compose
            success, stdout, stderr = self.ssh_service.execute_command(
                f"cd {app_dir} && docker compose up -d"
            )
            if not success:
                app.status = 'error'
                app.save(update_fields=['status'])
                return False, f"Container-Start fehlgeschlagen: {stderr}"
            
            # Prüfe Container-Status
            container_status = self.docker_service.get_container_status(app.container_name)
            if container_status == 'running':
                app.status = 'running'
                app.save(update_fields=['status'])
                
                # Aktualisiere Nginx-Konfiguration
                self._update_nginx_config()
                
                return True, "Container erfolgreich gestartet"
            else:
                app.status = 'error'
                app.save(update_fields=['status'])
                return False, f"Container läuft nicht (Status: {container_status})"
                
        except Exception as e:
            app.status = 'error'
            app.save(update_fields=['status'])
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def stop_container(self, app: App) -> Tuple[bool, str]:
        """
        Stoppt einen Container für eine App.
        
        Args:
            app: App-Instanz
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            # Setze Status auf "stopping"
            app.status = 'stopping'
            app.save(update_fields=['status'])
            
            # Stoppe Container
            success, error = self.docker_service.stop_container(app.container_name)
            if not success:
                app.status = 'error'
                app.save(update_fields=['status'])
                return False, error
            
            # Setze Status auf "stopped"
            app.status = 'stopped'
            app.save(update_fields=['status'])
            
            # Aktualisiere Nginx-Konfiguration
            self._update_nginx_config()
            
            return True, "Container erfolgreich gestoppt"
            
        except Exception as e:
            app.status = 'error'
            app.save(update_fields=['status'])
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def remove_container(self, app: App, remove_network: bool = False, remove_volume: bool = False) -> Tuple[bool, str]:
        """
        Entfernt einen Container für eine App.
        
        Args:
            app: App-Instanz
            remove_network: Ob das Netzwerk auch entfernt werden soll
            remove_volume: Ob das Volume auch entfernt werden soll
            
        Returns:
            Tuple (success, error_message)
        """
        try:
            # Stoppe Container zuerst falls er läuft
            if app.status == 'running':
                self.stop_container(app)
            
            # Entferne Container
            success, error = self.docker_service.remove_container(app.container_name, force=True)
            if not success and "nicht gefunden" not in error:
                return False, error
            
            # Entferne Netzwerk falls gewünscht
            if remove_network and app.docker_network:
                self.docker_service.remove_network(app.docker_network)
            
            # Entferne Volume falls gewünscht
            if remove_volume and app.volume_name:
                self.docker_service.remove_volume(app.volume_name)
            
            # Aktualisiere Nginx-Konfiguration
            self._update_nginx_config()
            
            return True, "Container erfolgreich entfernt"
            
        except Exception as e:
            return False, f"Unerwarteter Fehler: {str(e)}"
    
    def update_container_status(self, app: App) -> bool:
        """
        Aktualisiert den Container-Status basierend auf tatsächlichem Docker-Status.
        
        Args:
            app: App-Instanz
            
        Returns:
            True wenn Status aktualisiert wurde
        """
        try:
            container_status = self.docker_service.get_container_status(app.container_name)
            
            if container_status is None:
                # Container existiert nicht
                if app.status != 'stopped':
                    app.status = 'stopped'
                    app.save(update_fields=['status'])
                return True
            
            # Mappe Docker-Status zu App-Status
            status_mapping = {
                'running': 'running',
                'exited': 'stopped',
                'created': 'stopped',
                'restarting': 'starting',
                'paused': 'stopped',
            }
            
            new_status = status_mapping.get(container_status, 'error')
            if app.status != new_status:
                app.status = new_status
                app.save(update_fields=['status'])
            
            return True
            
        except Exception as e:
            app.status = 'error'
            app.save(update_fields=['status'])
            return False
    
    def _update_nginx_config(self) -> bool:
        """
        Aktualisiert die Nginx-Konfiguration für alle laufenden Apps.
        
        Returns:
            True wenn Konfiguration aktualisiert wurde
        """
        try:
            # Hole alle Apps
            apps = App.objects.all()
            
            # Generiere Upstream-Konfiguration
            upstream_config = self.nginx_generator.generate_upstream_config_for_apps(apps)
            upstream_path = self.nginx_generator.generate_nginx_upstream_file_path()
            
            # Generiere Location-Konfiguration
            location_config = self.nginx_generator.generate_location_config_for_apps(apps, use_ssl=False)
            location_path = self.nginx_generator.generate_nginx_config_file_path()
            
            # Schreibe Upstream-Konfiguration in temporäre Datei
            import tempfile
            with tempfile.NamedTemporaryFile(mode='w', suffix='.conf', delete=False) as tmp_upstream:
                tmp_upstream.write(upstream_config if upstream_config else "# Keine laufenden Apps\n")
                tmp_upstream_path = tmp_upstream.name
            
            # Schreibe Location-Konfiguration in temporäre Datei
            with tempfile.NamedTemporaryFile(mode='w', suffix='.conf', delete=False) as tmp_location:
                tmp_location.write(location_config if location_config else "# Keine laufenden Apps\n")
                tmp_location_path = tmp_location.name
            
            try:
                # Lade Upstream-Konfiguration auf Server hoch
                success, error = self.ssh_service.upload_file(tmp_upstream_path, upstream_path)
                if not success:
                    return False
                
                # Lade Location-Konfiguration auf Server hoch
                success, error = self.ssh_service.upload_file(tmp_location_path, location_path)
                if not success:
                    return False
                
                # Teste Nginx-Konfiguration
                success, stdout, stderr = self.ssh_service.execute_command(
                    "docker exec gsmartsol-nginx nginx -t"
                )
                if not success:
                    return False
                
                # Lade Nginx-Konfiguration neu
                success, stdout, stderr = self.ssh_service.execute_command(
                    "docker exec gsmartsol-nginx nginx -s reload"
                )
                if not success:
                    return False
                
                return True
            finally:
                os.unlink(tmp_upstream_path)
                os.unlink(tmp_location_path)
                
        except Exception as e:
            return False