from django import forms
from gestion_utilisateurs.models import Utilisateur
from gestion_postes.models import Poste

class UtilisateurForm(forms.ModelForm):
    class Meta:
        
        model = Utilisateur
        fields = ['matricule', 'email', 'prenom', 'nom', 'telephone', 
                 'date_naissance', 'lieu_naissance', 'ville_residence',
                 'situation_matrimoniale', 'nombre_enfants', 'poste_actuel',
                 'annee_entree', 'experience', 'diplome', 'competences', 'langues']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
            'experience': forms.Textarea(attrs={'rows': 3}),
            'competences': forms.Textarea(attrs={'rows': 3}),
            'langues': forms.Textarea(attrs={'rows': 2}),
        }

class PosteForm(forms.ModelForm):
    class Meta:
        model = Poste
        fields = ['intitule_poste', 'unite_travail', 'activites_poste',
                 'domaine_formation', 'diplome_minimum', 'competences_requises',
                 'exigences', 'qualites_attendues', 'effectif_demande']
        widgets = {
            'activites_poste': forms.Textarea(attrs={'rows': 4}),
            'competences_requises': forms.Textarea(attrs={'rows': 3}),
            'exigences': forms.Textarea(attrs={'rows': 2}),
            'qualites_attendues': forms.Textarea(attrs={'rows': 2}),
        }