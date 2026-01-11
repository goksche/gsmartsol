"""
Service für Sprint-Status-Verwaltung.
"""
from typing import Dict, List


class SprintStatusService:
    """Service für Sprint-Status-Tracking."""
    
    SPRINTS = [
        {
            'number': 1,
            'name': 'Basis-Infrastruktur & Django Setup',
            'status': 'completed',  # completed, in_progress, pending
            'features': [
                {'name': 'Django-Projekt initialisiert', 'completed': True},
                {'name': 'Docker-Compose Konfiguration', 'completed': True},
                {'name': 'PostgreSQL-Verbindung', 'completed': True},
                {'name': 'Basis-Models (User, App)', 'completed': True},
                {'name': 'Django Admin Interface', 'completed': True},
                {'name': 'Templates und Static Files', 'completed': True},
                {'name': 'Docker Socket Mount', 'completed': True},
                {'name': 'Deployment-Skripte', 'completed': True},
                {'name': 'Umgebungsvariablen-Management', 'completed': True},
                {'name': 'Homepage mit Sprint-Status', 'completed': True},
            ]
        },
        {
            'number': 2,
            'name': 'Benutzerverwaltung & OTP-System',
            'status': 'completed',
            'features': [
                {'name': 'Django-OTP Integration', 'completed': True},
                {'name': 'OTP-Versand per SMTP', 'completed': True},
                {'name': 'E-Mail-Whitelist System', 'completed': True},
                {'name': 'Login-View mit OTP', 'completed': True},
                {'name': 'Session-Management (JWT)', 'completed': True},
                {'name': 'Rollen-System', 'completed': True},
            ]
        },
        {
            'number': 3,
            'name': 'App-Registrierung & Docker Image Upload',
            'status': 'completed',
            'features': [
                {'name': 'Trivy-Integration', 'completed': True},
                {'name': 'File-Upload-Handler', 'completed': True},
                {'name': 'Image-Loading in Docker', 'completed': True},
                {'name': 'Port-Management System', 'completed': True},
                {'name': 'Container-Naming Convention', 'completed': True},
            ]
        },
        {
            'number': 4,
            'name': 'Container-Management & Nginx Routing',
            'status': 'completed',
            'features': [
                {'name': 'Docker Compose Generator', 'completed': True},
                {'name': 'Container Lifecycle Management', 'completed': True},
                {'name': 'Nginx-Konfiguration Generator', 'completed': True},
                {'name': 'Container-Status-Tracking', 'completed': True},
                {'name': 'Container-Isolation', 'completed': True},
                {'name': 'Resource Limits (CPU, RAM, Disk)', 'completed': True},
            ]
        },
        {
            'number': 5,
            'name': 'Dashboard - App-Übersicht & Status',
            'status': 'completed',
            'features': [
                {'name': 'Dashboard-View', 'completed': True},
                {'name': 'App-Kacheln UI', 'completed': True},
                {'name': 'Container-Status-Anzeige', 'completed': True},
                {'name': 'Basis-Metriken', 'completed': True},
                {'name': 'Responsive Design', 'completed': True},
                {'name': 'Projektstatus-Integration', 'completed': True},
            ]
        },
        {
            'number': 6,
            'name': 'Feedback-System - Backend & API',
            'status': 'completed',
            'features': [
                {'name': 'Feedback-Model', 'completed': True},
                {'name': 'Django REST Framework Setup', 'completed': True},
                {'name': 'Feedback-API-Endpunkte', 'completed': True},
                {'name': 'JWT-Authentifizierung für API', 'completed': True},
            ]
        },
        {
            'number': 7,
            'name': 'Feedback-Widget (JavaScript) & Integration',
            'status': 'pending',
            'features': [
                {'name': 'JavaScript-Widget', 'completed': False},
                {'name': 'Widget-Loader-Script', 'completed': False},
                {'name': 'Widget-UI (Modal/Dialog)', 'completed': False},
                {'name': 'Integration mit Feedback-API', 'completed': False},
            ]
        },
        {
            'number': 8,
            'name': 'Feedback-Verwaltung & Abschluss',
            'status': 'pending',
            'features': [
                {'name': 'Feedback-Verwaltungs-Interface', 'completed': False},
                {'name': 'Feedback-Liste mit Filterung', 'completed': False},
                {'name': 'Basis-Auswertungen', 'completed': False},
                {'name': 'Tägliches Trivy-Scanning', 'completed': False},
            ]
        },
    ]
    
    def get_current_sprint(self) -> Dict:
        """Gibt den aktuellen Sprint zurück (erster in_progress oder letzter completed)."""
        for sprint in self.SPRINTS:
            if sprint['status'] == 'in_progress':
                return sprint
        
        # Falls kein in_progress, gib den letzten completed zurück
        for sprint in reversed(self.SPRINTS):
            if sprint['status'] == 'completed':
                return sprint
        
        # Fallback: Erster Sprint
        return self.SPRINTS[0]
    
    def get_current_sprint_status(self) -> Dict:
        """Gibt detaillierten Status des aktuellen Sprints zurück."""
        current = self.get_current_sprint()
        completed_features = sum(1 for f in current['features'] if f['completed'])
        total_features = len(current['features'])
        progress = int((completed_features / total_features) * 100) if total_features > 0 else 0
        
        return {
            'sprint': current,
            'completed_features': completed_features,
            'total_features': total_features,
            'progress': progress,
        }
    
    def get_all_sprints_status(self) -> List[Dict]:
        """Gibt Status aller Sprints zurück."""
        return self.SPRINTS
    
    def get_overall_progress(self) -> Dict:
        """Gibt Gesamtfortschritt über alle Sprints zurück."""
        total_sprints = len(self.SPRINTS)
        completed_sprints = sum(1 for s in self.SPRINTS if s['status'] == 'completed')
        in_progress_sprints = sum(1 for s in self.SPRINTS if s['status'] == 'in_progress')
        
        total_features = sum(len(s['features']) for s in self.SPRINTS)
        completed_features = sum(
            sum(1 for f in s['features'] if f['completed'])
            for s in self.SPRINTS
        )
        
        return {
            'total_sprints': total_sprints,
            'completed_sprints': completed_sprints,
            'in_progress_sprints': in_progress_sprints,
            'pending_sprints': total_sprints - completed_sprints - in_progress_sprints,
            'total_features': total_features,
            'completed_features': completed_features,
            'overall_progress': int((completed_features / total_features) * 100) if total_features > 0 else 0,
        }
    
    def get_generation_progress(self) -> Dict:
        """
        Berechnet den Generierungs-Fortschritt (55% Gesamtgewichtung).
        Basierend auf abgeschlossenen Features aller Sprints.
        """
        total_features = sum(len(s['features']) for s in self.SPRINTS)
        completed_features = sum(
            sum(1 for f in s['features'] if f['completed'])
            for s in self.SPRINTS
        )
        progress = int((completed_features / total_features) * 100) if total_features > 0 else 0
        
        return {
            'progress': progress,
            'completed_features': completed_features,
            'total_features': total_features,
            'weight': 55,  # 55% des Gesamtfortschritts
        }
    
    def get_testing_progress(self) -> Dict:
        """
        Berechnet den Testing-Fortschritt (25% Gesamtgewichtung).
        Wird später genauer definiert - für jetzt basierend auf Sprint-Status.
        """
        # Testing-Fortschritt wird später genauer definiert
        # Für jetzt: Sprints mit Status 'completed' gelten als getestet
        total_sprints = len(self.SPRINTS)
        completed_sprints = sum(1 for s in self.SPRINTS if s['status'] == 'completed')
        progress = int((completed_sprints / total_sprints) * 100) if total_sprints > 0 else 0
        
        return {
            'progress': progress,
            'completed_sprints': completed_sprints,
            'total_sprints': total_sprints,
            'weight': 25,  # 25% des Gesamtfortschritts
        }
    
    def get_design_progress(self) -> Dict:
        """
        Berechnet den Design-Fortschritt (20% Gesamtgewichtung).
        Wird später genauer definiert.
        """
        # Design-Fortschritt wird später genauer definiert
        # Für jetzt: Startwert 0%
        progress = 0
        
        return {
            'progress': progress,
            'weight': 20,  # 20% des Gesamtfortschritts
        }
    
    def get_go_live_progress(self) -> Dict:
        """
        Berechnet den Go-Live-Fortschritt basierend auf gewichteten Fortschritten.
        Abhängig von Generierung (55%), Testing (25%) und Design (20%).
        """
        generation = self.get_generation_progress()
        testing = self.get_testing_progress()
        design = self.get_design_progress()
        
        # Gewichtete Berechnung: Generierung * 0.55 + Testing * 0.25 + Design * 0.20
        weighted_progress = (
            generation['progress'] * (generation['weight'] / 100) +
            testing['progress'] * (testing['weight'] / 100) +
            design['progress'] * (design['weight'] / 100)
        )
        progress = int(weighted_progress)
        
        return {
            'progress': progress,
            'generation': generation['progress'],
            'testing': testing['progress'],
            'design': design['progress'],
            'generation_weight': generation['weight'],
            'testing_weight': testing['weight'],
            'design_weight': design['weight'],
        }
    
    def get_detailed_progress(self) -> Dict:
        """
        Gibt detaillierten Fortschritt mit allen Kategorien zurück.
        """
        generation = self.get_generation_progress()
        testing = self.get_testing_progress()
        design = self.get_design_progress()
        go_live = self.get_go_live_progress()
        
        return {
            'generation': generation,
            'testing': testing,
            'design': design,
            'go_live': go_live,
        }
