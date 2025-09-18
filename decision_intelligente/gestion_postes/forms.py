# gestion_postes/forms.py
from django import forms
from .models import Poste

class FormulaireCreationPoste(forms.ModelForm):
    class Meta:
        model = Poste
        fields = [
            'unite_travail', 'intitule_poste', 'activites_poste',
            'domaine_formation', 'diplome_minimum', 
            'competences_requises', 'exigences',  # ✅ Utilisez ces champs qui existent
            'qualites_attendues', 'effectif_demande'
        ]
        widgets = {
            'unite_travail': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Entrez l\'unité de travail',
                'required': True
            }),
            'intitule_poste': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Entrez l\'intitulé du poste',
                'required': True
            }),
            'activites_poste': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Décrivez les activités du poste',
                'required': True
            }),
            'domaine_formation': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Entrez le domaine de formation',
                'required': True
            }),
            'diplome_minimum': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Entrez le diplôme minimum',
                'required': True
            }),
            'competences_requises': forms.Textarea(attrs={  # ✅ Changé
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Listez les compétences requises',
                'required': True
            }),
            'exigences': forms.Textarea(attrs={  # ✅ Changé
                'class': 'form-control',
                'rows': 2,
                'placeholder': 'Indiquez les exigences spécifiques'
            }),
            'qualites_attendues': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Entrez les qualités attendues',
                'required': True
            }),
            'effectif_demande': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Indiquez l\'effectif demandé',
                'min': 1,
                'required': True
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Ajouter des labels personnalisés
        self.fields['competences_requises'].label = "Compétences requises"
        self.fields['exigences'].label = "Exigences supplémentaires"
        self.fields['qualites_attendues'].label = "Qualités attendues"
        self.fields['effectif_demande'].label = "Effectif demandé"

class FormulaireModificationPoste(forms.ModelForm):
    class Meta:
        model = Poste
        fields = [
            'unite_travail', 'intitule_poste', 'activites_poste',
            'domaine_formation', 'diplome_minimum', 
            'competences_requises', 'exigences',  # ✅ Utilisez ces champs qui existent
            'qualites_attendues', 'effectif_demande', 'est_actif'
        ]
        widgets = {
            'unite_travail': forms.TextInput(attrs={'class': 'form-control'}),
            'intitule_poste': forms.TextInput(attrs={'class': 'form-control'}),
            'activites_poste': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'domaine_formation': forms.TextInput(attrs={'class': 'form-control'}),
            'diplome_minimum': forms.TextInput(attrs={'class': 'form-control'}),
            'competences_requises': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),  # ✅ Changé
            'exigences': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),  # ✅ Changé
            'qualites_attendues': forms.TextInput(attrs={'class': 'form-control'}),
            'effectif_demande': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'est_actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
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
