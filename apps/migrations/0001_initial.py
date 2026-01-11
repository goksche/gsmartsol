# Generated migration for initial models

from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.CreateModel(
            name='User',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('password', models.CharField(max_length=128, verbose_name='password')),
                ('last_login', models.DateTimeField(blank=True, null=True, verbose_name='last login')),
                ('is_superuser', models.BooleanField(default=False, help_text='Designates that this user has all permissions without explicitly assigning them.', verbose_name='superuser status')),
                ('username', models.CharField(error_messages={'unique': 'A user with that username already exists.'}, help_text='Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.', max_length=150, unique=True, verbose_name='username')),
                ('first_name', models.CharField(blank=True, max_length=150, verbose_name='first name')),
                ('last_name', models.CharField(blank=True, max_length=150, verbose_name='last name')),
                ('is_staff', models.BooleanField(default=False, help_text='Designates whether the user can log into this admin site.', verbose_name='staff status')),
                ('is_active', models.BooleanField(default=True, help_text='Designates whether this user should be treated as active. Unselect this instead of deleting accounts.', verbose_name='active')),
                ('date_joined', models.DateTimeField(auto_now_add=True, verbose_name='date joined')),
                ('email', models.EmailField(max_length=254, unique=True, verbose_name='E-Mail')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Erstellt am')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Aktualisiert am')),
                ('groups', models.ManyToManyField(blank=True, help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.', related_name='user_set', related_query_name='user', to='auth.group', verbose_name='groups')),
                ('user_permissions', models.ManyToManyField(blank=True, help_text='Specific permissions for this user.', related_name='user_set', related_query_name='user', to='auth.permission', verbose_name='user permissions')),
            ],
            options={
                'verbose_name': 'Benutzer',
                'verbose_name_plural': 'Benutzer',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='App',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=255, verbose_name='App-Name')),
                ('description', models.TextField(blank=True, verbose_name='Beschreibung')),
                ('image_name', models.CharField(blank=True, max_length=255, verbose_name='Docker Image Name')),
                ('image_tag', models.CharField(default='latest', max_length=100, verbose_name='Docker Image Tag')),
                ('container_name', models.CharField(max_length=255, unique=True, verbose_name='Container Name')),
                ('port', models.IntegerField(unique=True, validators=[django.core.validators.MinValueValidator(8000), django.core.validators.MaxValueValidator(65535)], verbose_name='Port')),
                ('status', models.CharField(choices=[('stopped', 'Gestoppt'), ('running', 'Läuft'), ('error', 'Fehler'), ('starting', 'Startet'), ('stopping', 'Stoppt')], default='stopped', max_length=20, verbose_name='Status')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Erstellt am')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Aktualisiert am')),
                ('docker_network', models.CharField(blank=True, max_length=255, verbose_name='Docker Network')),
                ('volume_name', models.CharField(blank=True, max_length=255, verbose_name='Volume Name')),
                ('docker_image_file', models.FileField(blank=True, help_text='Docker Image als tar-Archiv (max. 450MB)', null=True, upload_to='docker_images/', verbose_name='Docker Image Datei (tar)')),
                ('trivy_scan_status', models.CharField(choices=[('not_scanned', 'Nicht gescannt'), ('scanning', 'Scan läuft'), ('passed', 'Scan erfolgreich'), ('failed', 'Scan fehlgeschlagen'), ('vulnerabilities_found', 'Schwachstellen gefunden')], default='not_scanned', max_length=30, verbose_name='Trivy Scan-Status')),
                ('trivy_scan_result', models.JSONField(blank=True, default=dict, verbose_name='Trivy Scan-Ergebnis')),
                ('trivy_scan_date', models.DateTimeField(blank=True, null=True, verbose_name='Trivy Scan-Datum')),
                ('cpu_limit', models.DecimalField(decimal_places=2, default=1.0, help_text='CPU-Limit in Cores (z.B. 1.0 = 1 Core, 0.5 = halber Core)', max_digits=5, validators=[django.core.validators.MinValueValidator(0.1)], verbose_name='CPU Limit')),
                ('memory_limit_mb', models.IntegerField(default=512, help_text='Speicherlimit in Megabyte', validators=[django.core.validators.MinValueValidator(64)], verbose_name='Memory Limit (MB)')),
                ('disk_limit_gb', models.IntegerField(default=10, help_text='Speicherplatzlimit in Gigabyte', validators=[django.core.validators.MinValueValidator(1)], verbose_name='Disk Limit (GB)')),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_apps', to='apps.user', verbose_name='Erstellt von')),
            ],
            options={
                'verbose_name': 'App',
                'verbose_name_plural': 'Apps',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='WhitelistedEmail',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('email', models.EmailField(max_length=254, unique=True, verbose_name='E-Mail-Adresse')),
                ('is_active', models.BooleanField(default=True, verbose_name='Aktiv')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Erstellt am')),
                ('notes', models.TextField(blank=True, verbose_name='Notizen')),
                ('created_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='whitelisted_emails', to='apps.user', verbose_name='Erstellt von')),
            ],
            options={
                'verbose_name': 'Whitelisted E-Mail',
                'verbose_name_plural': 'Whitelisted E-Mails',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddField(
            model_name='app',
            name='created_by',
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_apps', to='apps.user', verbose_name='Erstellt von'),
        ),
    ]