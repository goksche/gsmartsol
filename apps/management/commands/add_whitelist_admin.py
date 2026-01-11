"""
Django Management Command: E-Mail zur Whitelist hinzufügen und als Admin einrichten.

Verwendung:
    python manage.py add_whitelist_admin goksche23@gmail.com
"""
from django.core.management.base import BaseCommand
from apps.models import WhitelistedEmail, User


class Command(BaseCommand):
    help = 'Fügt eine E-Mail-Adresse zur Whitelist hinzu und richtet den Benutzer als Admin ein'

    def add_arguments(self, parser):
        parser.add_argument(
            'email',
            type=str,
            help='E-Mail-Adresse, die zur Whitelist hinzugefügt werden soll'
        )

    def handle(self, *args, **options):
        email = options['email'].strip().lower()
        
        try:
            # E-Mail zur Whitelist hinzufügen
            whitelist_email, created = WhitelistedEmail.objects.get_or_create(
                email=email,
                defaults={
                    'is_active': True
                }
            )
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ E-Mail {email} wurde zur Whitelist hinzugefügt')
                )
            else:
                # Stelle sicher, dass sie aktiv ist
                if not whitelist_email.is_active:
                    whitelist_email.is_active = True
                    whitelist_email.save()
                    self.stdout.write(
                        self.style.SUCCESS(f'✅ E-Mail {email} wurde in der Whitelist aktiviert')
                    )
                else:
                    self.stdout.write(
                        self.style.SUCCESS(f'✅ E-Mail {email} ist bereits in der Whitelist')
                    )
            
            # Benutzer erstellen/bearbeiten und als Admin markieren
            user, user_created = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email,
                    'is_active': True,
                    'is_staff': True,
                    'is_superuser': True
                }
            )
            
            if user_created:
                self.stdout.write(
                    self.style.SUCCESS(f'✅ Benutzer {email} wurde erstellt und als Admin konfiguriert')
                )
            else:
                # Falls Benutzer bereits existiert, Admin-Rechte setzen
                updated = False
                if not user.is_staff:
                    user.is_staff = True
                    updated = True
                if not user.is_superuser:
                    user.is_superuser = True
                    updated = True
                if not user.is_active:
                    user.is_active = True
                    updated = True
                
                if updated:
                    user.save()
                    self.stdout.write(
                        self.style.SUCCESS(f'✅ Benutzer {email} wurde als Admin konfiguriert')
                    )
                else:
                    self.stdout.write(
                        self.style.SUCCESS(f'✅ Benutzer {email} ist bereits als Admin konfiguriert')
                    )
            
            self.stdout.write('')
            self.stdout.write(
                self.style.SUCCESS(f'✅ Erfolgreich! Sie können sich jetzt mit {email} einloggen.')
            )
            self.stdout.write(
                self.style.SUCCESS('   Login-URL: http://46.62.173.242/login/ oder http://gsmartsol.ch/login/')
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Fehler: {e}')
            )
            raise
