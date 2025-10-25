from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Ancien, Experience, Evenement

class AncienForm(forms.ModelForm):
    class Meta:
        model = Ancien
        fields = [
            'nom', 'prenom', 'sexe', 'date_naissance', 'email', 'telephone', 'adresse', 'photo',
            'diplome', 'annee_obtention', 'statut_actuel', 'entreprise_actuelle', 'poste_actuel'
        ]
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
            'adresse': forms.Textarea(attrs={'rows': 3}),
        }

class PhotoProfilForm(forms.ModelForm):
    class Meta:
        model = Ancien
        fields = ['photo']
        widgets = {
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'photo': 'Nouvelle photo de profil',
        }

class ExperienceForm(forms.ModelForm):
    class Meta:
        model = Experience
        fields = ['entreprise', 'poste', 'description', 'date_debut', 'date_fin', 'est_actuel']
        widgets = {
            'date_debut': forms.DateInput(attrs={'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'type': 'date'}),
            'description': forms.Textarea(attrs={'rows': 4}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        est_actuel = cleaned_data.get('est_actuel')
        date_fin = cleaned_data.get('date_fin')
        
        if est_actuel and date_fin:
            raise forms.ValidationError("Si c'est votre emploi actuel, ne renseignez pas de date de fin.")
        elif not est_actuel and not date_fin:
            raise forms.ValidationError("Veuillez indiquer une date de fin pour cette expérience.")
        
        return cleaned_data

class ConnexionForm(forms.Form):
    username = forms.CharField(label="Nom d'utilisateur")
    password = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)
    
class EvenementForm(forms.ModelForm):
    class Meta:
        model = Evenement
        fields = ['titre', 'description', 'date', 'lieu', 'image']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'lieu': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }