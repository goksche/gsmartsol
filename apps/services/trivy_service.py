"""
Trivy Service für Vulnerability-Scanning von Docker Images.
"""
import json
import subprocess
import os
from django.conf import settings
from typing import Dict, Optional, Tuple
from apps.services.ssh_service import SSHService


class TrivyService:
    """Service für Trivy Vulnerability-Scanning."""
    
    def __init__(self):
        """Initialisiert Trivy Service."""
        self.trivy_path = settings.TRIVY_PATH
        self.cache_dir = settings.TRIVY_CACHE_DIR
        self.ssh_service = SSHService()
    
    def _execute_trivy_command(self, command: str) -> Tuple[bool, str, str]:
        """
        Führt Trivy-Befehl auf dem Server aus (via SSH).
        
        Args:
            command: Trivy-Befehl der ausgeführt werden soll
            
        Returns:
            Tuple (success, stdout, stderr)
        """
        return self.ssh_service.execute_command(command)
    
    def scan_image_file(self, image_file_path: str, image_name: str = None) -> Dict:
        """
        Scannt ein Docker Image (tar-Datei) auf Schwachstellen.
        
        Args:
            image_file_path: Pfad zur tar-Datei auf dem Server
            image_name: Optional: Name des Images für bessere Berichte
            
        Returns:
            Dictionary mit Scan-Ergebnissen:
            {
                'success': bool,
                'vulnerabilities': list,
                'severity_counts': dict,
                'summary': str,
                'raw_output': str
            }
        """
        # Prüfe ob Datei existiert
        check_cmd = f"test -f {image_file_path}"
        success, _, stderr = self._execute_trivy_command(check_cmd)
        if not success:
            return {
                'success': False,
                'error': f'Image-Datei nicht gefunden: {image_file_path}',
                'vulnerabilities': [],
                'severity_counts': {},
                'summary': 'Fehler: Image-Datei nicht gefunden',
                'raw_output': stderr
            }
        
        # Trivy-Befehl: Scan tar-Archiv
        # Format: JSON für einfaches Parsing
        scan_cmd = f"{self.trivy_path} image --input {image_file_path} --format json --cache-dir {self.cache_dir} --no-progress"
        
        success, stdout, stderr = self._execute_trivy_command(scan_cmd)
        
        if not success:
            return {
                'success': False,
                'error': f'Trivy-Scan fehlgeschlagen: {stderr}',
                'vulnerabilities': [],
                'severity_counts': {},
                'summary': f'Fehler: {stderr}',
                'raw_output': stderr
            }
        
        try:
            # Parse JSON-Output
            result = json.loads(stdout) if stdout else {}
            
            # Extrahiere Vulnerabilities
            vulnerabilities = []
            severity_counts = {
                'CRITICAL': 0,
                'HIGH': 0,
                'MEDIUM': 0,
                'LOW': 0,
                'UNKNOWN': 0
            }
            
            # Trivy JSON-Format: results ist Liste von Results pro Target
            results = result.get('Results', [])
            for target_result in results:
                target_vulns = target_result.get('Vulnerabilities', [])
                for vuln in target_vulns:
                    vulnerabilities.append({
                        'vulnerability_id': vuln.get('VulnerabilityID', ''),
                        'pkg_name': vuln.get('PkgName', ''),
                        'installed_version': vuln.get('InstalledVersion', ''),
                        'severity': vuln.get('Severity', 'UNKNOWN'),
                        'title': vuln.get('Title', ''),
                        'description': vuln.get('Description', ''),
                    })
                    
                    severity = vuln.get('Severity', 'UNKNOWN').upper()
                    if severity in severity_counts:
                        severity_counts[severity] += 1
            
            # Erstelle Summary
            total_vulns = len(vulnerabilities)
            critical_high = severity_counts['CRITICAL'] + severity_counts['HIGH']
            
            if total_vulns == 0:
                summary = "Keine Schwachstellen gefunden. Image ist sicher."
            elif critical_high > 0:
                summary = f"{total_vulns} Schwachstellen gefunden ({critical_high} kritisch/hoch)"
            else:
                summary = f"{total_vulns} Schwachstellen gefunden (nur mittel/niedrig)"
            
            return {
                'success': True,
                'vulnerabilities': vulnerabilities,
                'severity_counts': severity_counts,
                'summary': summary,
                'raw_output': stdout,
                'total_vulnerabilities': total_vulns,
                'has_critical_or_high': critical_high > 0
            }
            
        except json.JSONDecodeError as e:
            return {
                'success': False,
                'error': f'Fehler beim Parsen des Trivy-Outputs: {str(e)}',
                'vulnerabilities': [],
                'severity_counts': {},
                'summary': f'Parse-Fehler: {str(e)}',
                'raw_output': stdout
            }
    
    def scan_image_name(self, image_name: str) -> Dict:
        """
        Scannt ein Docker Image anhand seines Namens (Image muss bereits in Docker geladen sein).
        
        Args:
            image_name: Docker Image Name (z.B. 'myapp:latest')
            
        Returns:
            Dictionary mit Scan-Ergebnissen (gleiches Format wie scan_image_file)
        """
        # Trivy-Befehl: Scan Image-Name
        scan_cmd = f"{self.trivy_path} image --format json --cache-dir {self.cache_dir} --no-progress {image_name}"
        
        success, stdout, stderr = self._execute_trivy_command(scan_cmd)
        
        if not success:
            return {
                'success': False,
                'error': f'Trivy-Scan fehlgeschlagen: {stderr}',
                'vulnerabilities': [],
                'severity_counts': {},
                'summary': f'Fehler: {stderr}',
                'raw_output': stderr
            }
        
        try:
            result = json.loads(stdout) if stdout else {}
            
            vulnerabilities = []
            severity_counts = {
                'CRITICAL': 0,
                'HIGH': 0,
                'MEDIUM': 0,
                'LOW': 0,
                'UNKNOWN': 0
            }
            
            results = result.get('Results', [])
            for target_result in results:
                target_vulns = target_result.get('Vulnerabilities', [])
                for vuln in target_vulns:
                    vulnerabilities.append({
                        'vulnerability_id': vuln.get('VulnerabilityID', ''),
                        'pkg_name': vuln.get('PkgName', ''),
                        'installed_version': vuln.get('InstalledVersion', ''),
                        'severity': vuln.get('Severity', 'UNKNOWN'),
                        'title': vuln.get('Title', ''),
                        'description': vuln.get('Description', ''),
                    })
                    
                    severity = vuln.get('Severity', 'UNKNOWN').upper()
                    if severity in severity_counts:
                        severity_counts[severity] += 1
            
            total_vulns = len(vulnerabilities)
            critical_high = severity_counts['CRITICAL'] + severity_counts['HIGH']
            
            if total_vulns == 0:
                summary = "Keine Schwachstellen gefunden. Image ist sicher."
            elif critical_high > 0:
                summary = f"{total_vulns} Schwachstellen gefunden ({critical_high} kritisch/hoch)"
            else:
                summary = f"{total_vulns} Schwachstellen gefunden (nur mittel/niedrig)"
            
            return {
                'success': True,
                'vulnerabilities': vulnerabilities,
                'severity_counts': severity_counts,
                'summary': summary,
                'raw_output': stdout,
                'total_vulnerabilities': total_vulns,
                'has_critical_or_high': critical_high > 0
            }
            
        except json.JSONDecodeError as e:
            return {
                'success': False,
                'error': f'Fehler beim Parsen des Trivy-Outputs: {str(e)}',
                'vulnerabilities': [],
                'severity_counts': {},
                'summary': f'Parse-Fehler: {str(e)}',
                'raw_output': stdout
            }
    
    @staticmethod
    def is_trivy_installed() -> bool:
        """
        Prüft ob Trivy auf dem Server installiert ist.
        
        Returns:
            True wenn Trivy verfügbar, sonst False
        """
        ssh_service = SSHService()
        success, _, _ = ssh_service.execute_command('which trivy || command -v trivy')
        return success
