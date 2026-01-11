"""
Forms für Apps.
"""
from django import forms
from .models import App


class AppAdminForm(forms.ModelForm):
    """Form für App-Admin mit Docker Image Upload."""
    
    class Meta:
        model = App
        fields = '__all__'
        widgets = {
            'docker_image_file': forms.FileInput(attrs={
                'accept': '.tar,.tar.gz',
                'class': 'file-input'
            }),
            'description': forms.Textarea(attrs={'rows': 3}),
        }
    
    def clean_docker_image_file(self):
        """Validiert Docker Image-Datei."""
        uploaded_file = self.cleaned_data.get('docker_image_file')
        if uploaded_file:
            # Prüfe Dateigröße (450MB)
            max_size = 471859200
            if uploaded_file.size > max_size:
                raise forms.ValidationError(
                    f'Datei zu groß. Maximale Größe: {max_size / 1024 / 1024:.0f}MB'
                )
            
            # Prüfe Dateityp
            filename = uploaded_file.name.lower()
            if not (filename.endswith('.tar') or filename.endswith('.tar.gz')):
                raise forms.ValidationError(
                    'Ungültiges Dateiformat. Bitte verwenden Sie ein tar-Archiv (.tar oder .tar.gz)'
                )
        
        return uploaded_file
