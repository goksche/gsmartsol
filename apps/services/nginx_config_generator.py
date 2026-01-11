"""
Nginx-Konfiguration Generator Service.
Generiert Nginx-Konfigurationsdateien für App-Routing.
"""
from typing import List, Dict
from apps.models import App


class NginxConfigGenerator:
    """Service für Nginx-Konfigurationsgenerierung."""
    
    @staticmethod
    def generate_location_block(app: App, use_ssl: bool = False) -> str:
        """
        Generiert einen Nginx location-Block für eine App.
        
        Args:
            app: App-Instanz
            use_ssl: Ob SSL verwendet werden soll
            
        Returns:
            Nginx location-Block als String
        """
        # App-Pfad basierend auf Container-Name (z.B. /App-1)
        app_path = f"/App-{app.pk}"
        
        # Upstream-Name
        upstream_name = f"app_{app.pk}"
        
        # Location-Block
        location_block = f"""
    # App: {app.name} (ID: {app.pk})
    location {app_path}/ {{
        proxy_pass http://{upstream_name}/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
        
        # WebSocket Support (falls benötigt)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }}
"""
        return location_block
    
    @staticmethod
    def generate_upstream_block(app: App) -> str:
        """
        Generiert einen Nginx upstream-Block für eine App.
        
        Args:
            app: App-Instanz
            
        Returns:
            Nginx upstream-Block als String
        """
        upstream_name = f"app_{app.pk}"
        # Verwende localhost, da Container im gleichen Docker-Netzwerk sind
        upstream_block = f"""
    # Upstream für App: {app.name} (ID: {app.pk})
    upstream {upstream_name} {{
        server {app.container_name}:{app.port};
    }}
"""
        return upstream_block
    
    @staticmethod
    def generate_upstream_config_for_apps(apps: List[App]) -> str:
        """
        Generiert Nginx-Upstream-Konfiguration für mehrere Apps.
        
        Args:
            apps: Liste von App-Instanzen
            
        Returns:
            Nginx-Upstream-Konfiguration als String
        """
        # Filtere nur laufende Apps
        running_apps = [app for app in apps if app.status == 'running']
        
        if not running_apps:
            return ""
        
        # Generiere Upstream-Blocks
        upstream_blocks = "\n".join([
            NginxConfigGenerator.generate_upstream_block(app)
            for app in running_apps
        ])
        
        config = f"""
# Upstream-Definitionen für Apps
{upstream_blocks}
"""
        return config
    
    @staticmethod
    def generate_location_config_for_apps(apps: List[App], use_ssl: bool = False) -> str:
        """
        Generiert Nginx-Location-Konfiguration für mehrere Apps.
        
        Args:
            apps: Liste von App-Instanzen
            use_ssl: Ob SSL verwendet werden soll
            
        Returns:
            Nginx-Location-Konfiguration als String
        """
        # Filtere nur laufende Apps
        running_apps = [app for app in apps if app.status == 'running']
        
        if not running_apps:
            return ""
        
        # Generiere Location-Blocks
        location_blocks = "\n".join([
            NginxConfigGenerator.generate_location_block(app, use_ssl)
            for app in running_apps
        ])
        
        config = f"""
# Location-Blocks für Apps
{location_blocks}
"""
        return config
    
    @staticmethod
    def generate_nginx_config_for_apps(apps: List[App], use_ssl: bool = False) -> str:
        """
        Generiert eine vollständige Nginx-Konfiguration für mehrere Apps.
        DEPRECATED: Verwende stattdessen generate_upstream_config_for_apps und generate_location_config_for_apps.
        
        Args:
            apps: Liste von App-Instanzen
            use_ssl: Ob SSL verwendet werden soll
            
        Returns:
            Vollständige Nginx-Konfiguration als String
        """
        upstream_config = NginxConfigGenerator.generate_upstream_config_for_apps(apps)
        location_config = NginxConfigGenerator.generate_location_config_for_apps(apps, use_ssl)
        
        return upstream_config + "\n" + location_config
    
    @staticmethod
    def generate_nginx_config_file_path() -> str:
        """
        Generiert den Pfad für die Nginx-App-Konfigurationsdatei.
        
        Returns:
            Vollständiger Pfad zur Nginx-Konfigurationsdatei
        """
        return '/etc/nginx/conf.d/apps.conf'
    
    @staticmethod
    def generate_nginx_upstream_file_path() -> str:
        """
        Generiert den Pfad für die Nginx-Upstream-Konfigurationsdatei.
        
        Returns:
            Vollständiger Pfad zur Nginx-Upstream-Konfigurationsdatei
        """
        return '/etc/nginx/conf.d/apps-upstream.conf'