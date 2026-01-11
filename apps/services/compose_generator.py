"""
Docker Compose Generator Service.
Generiert docker-compose.yml Dateien für einzelne Apps.
"""
import yaml
from typing import Dict, Any
from apps.models import App


class ComposeGenerator:
    """Service für Docker Compose Datei-Generierung."""
    
    @staticmethod
    def generate_compose_content(app: App) -> str:
        """
        Generiert Docker Compose YAML-Inhalt für eine App.
        
        Args:
            app: App-Instanz
            
        Returns:
            YAML-String mit Docker Compose Konfiguration
        """
        if not app.image_name:
            raise ValueError("App hat kein Docker Image konfiguriert")
        
        # Generiere Network-Name falls nicht vorhanden
        network_name = app.docker_network or f"gsmartsol-network-{app.pk}"
        
        # Generiere Volume-Name falls nicht vorhanden
        volume_name = app.volume_name or f"gsmartsol-volume-{app.pk}"
        
        # Berechne Memory-Limit in Bytes
        memory_bytes = app.memory_limit_mb * 1024 * 1024
        
        # CPU-Limit als String (z.B. "1.0" oder "0.5")
        cpu_limit = str(app.cpu_limit)
        
        # Docker Compose Konfiguration
        compose_config = {
            'version': '3.8',
            'services': {
                'app': {
                    'image': app.get_full_image_name(),
                    'container_name': app.container_name,
                    'ports': [
                        f"{app.port}:{app.port}"
                    ],
                    'networks': [network_name],
                    'volumes': [
                        f"{volume_name}:/data"
                    ],
                    'restart': 'unless-stopped',
                    'deploy': {
                        'resources': {
                            'limits': {
                                'cpus': cpu_limit,
                                'memory': f"{memory_bytes}b"
                            },
                            'reservations': {
                                'cpus': cpu_limit,
                                'memory': f"{memory_bytes}b"
                            }
                        }
                    },
                    'labels': {
                        'com.gsmartsol.app_id': str(app.pk),
                        'com.gsmartsol.app_name': app.name,
                        'com.gsmartsol.managed': 'true'
                    }
                }
            },
            'networks': {
                network_name: {
                    'driver': 'bridge',
                    'name': network_name
                }
            },
            'volumes': {
                volume_name: {
                    'name': volume_name
                }
            }
        }
        
        # Konvertiere zu YAML-String
        return yaml.dump(compose_config, default_flow_style=False, sort_keys=False)
    
    @staticmethod
    def generate_compose_file_path(app: App, base_path: str = '/opt/gsmartsol/apps') -> str:
        """
        Generiert den Pfad für die Docker Compose Datei.
        
        Args:
            app: App-Instanz
            base_path: Basis-Verzeichnis für App-Compose-Dateien
            
        Returns:
            Vollständiger Pfad zur compose.yml Datei
        """
        import os
        app_dir = os.path.join(base_path, f"app-{app.pk}")
        return os.path.join(app_dir, 'docker-compose.yml')