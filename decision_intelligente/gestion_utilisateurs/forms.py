from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import Utilisateur
from gestion_postes.models import Poste




class FormulaireCreationUtilisateur(UserCreationForm):
    password1 = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False
    )
    password2 = forms.CharField(
        label="Confirmation du mot de passe",
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        required=False
    )
    
    class Meta:
        model = Utilisateur
        fields = [
            'matricule', 'email', 'prenom', 'nom', 
            'telephone', 'date_naissance', 'lieu_naissance', 'ville_residence', 
            'situation_matrimoniale', 'nombre_enfants', 'poste_actuel', 
            'annee_entree', 'experience', 'diplome', 
            'competences', 'langues', 'role', 'type_contrat'  # Removed 'profil_type', added 'type_contrat'
        ]
        widgets = {
            'matricule': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'lieu_naissance': forms.TextInput(attrs={'class': 'form-control'}),
            'ville_residence': forms.TextInput(attrs={'class': 'form-control'}),
            'situation_matrimoniale': forms.Select(attrs={'class': 'form-select'}),
            'nombre_enfants': forms.NumberInput(attrs={'class': 'form-control'}),
            'poste_actuel': forms.TextInput(attrs={'class': 'form-control'}),
            'annee_entree': forms.NumberInput(attrs={'class': 'form-control'}),
            'experience': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'diplome': forms.TextInput(attrs={'class': 'form-control'}),
            'competences': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'langues': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'type_contrat': forms.Select(attrs={'class': 'form-select'}),
        }

    
    def save(self, commit=True):
        user = super().save(commit=False)
        # Générer un mot de passe par défaut si non fourni
        if not self.cleaned_data.get('password1'):
            password = Utilisateur.objects.make_random_password()
            user.set_password(password)
        else:
            user.set_password(self.cleaned_data["password1"])
        
        if commit:
            user.save()
        return user

class FormulaireModificationUtilisateur(UserChangeForm):
    password = None  # On ne gère pas le mot de passe ici
    
    class Meta:
        model = Utilisateur
        fields = [
            'matricule', 'email', 'prenom', 'nom', 
            'telephone', 'date_naissance', 'lieu_naissance', 'ville_residence', 
            'situation_matrimoniale', 'nombre_enfants', 'poste_actuel', 
            'annee_entree', 'experience', 'diplome', 
            'competences', 'langues', 'role', 'type_contrat', 'est_actif'  # Removed 'profil_type', added 'type_contrat'
        ]
        widgets = {
            'matricule': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'lieu_naissance': forms.TextInput(attrs={'class': 'form-control'}),
            'ville_residence': forms.TextInput(attrs={'class': 'form-control'}),
            'situation_matrimoniale': forms.Select(attrs={'class': 'form-select'}),
            'nombre_enfants': forms.NumberInput(attrs={'class': 'form-control'}),
            'poste_actuel': forms.TextInput(attrs={'class': 'form-control'}),
            'annee_entree': forms.NumberInput(attrs={'class': 'form-control'}),
            'experience': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'diplome': forms.TextInput(attrs={'class': 'form-control'}),
            'competences': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'langues': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'type_contrat': forms.Select(attrs={'class': 'form-select'}),
            'est_actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class UtilisateurForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ['matricule', 'email', 'prenom', 'nom', 'telephone', 
                 'date_naissance', 'lieu_naissance', 'ville_residence',
                 'situation_matrimoniale', 'nombre_enfants', 'poste_actuel',
                 'annee_entree', 'experience', 'diplome', 'competences', 'langues']
        widgets = {
            'matricule': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'lieu_naissance': forms.TextInput(attrs={'class': 'form-control'}),
            'ville_residence': forms.TextInput(attrs={'class': 'form-control'}),
            'situation_matrimoniale': forms.Select(attrs={'class': 'form-select'}),
            'nombre_enfants': forms.NumberInput(attrs={'class': 'form-control'}),
            'poste_actuel': forms.TextInput(attrs={'class': 'form-control'}),
            'annee_entree': forms.NumberInput(attrs={'class': 'form-control'}),
            'experience': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'diplome': forms.TextInput(attrs={'class': 'form-control'}),
            'competences': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'langues': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }