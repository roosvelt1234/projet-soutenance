from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from gestion_utilisateurs.models import Utilisateur
from gestion_postes.models import Poste
from calcul_adequation.models import CalculAdequation
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib import messages
from django.db.models import Avg
from gestion_utilisateurs.models import HistoriqueModification
from django.contrib.auth.forms import PasswordChangeForm
from gestion_utilisateurs.models import Utilisateur, OperationValidation







def _verifier_role_utilisateur(request, roles_autorises, message_erreur):
    """Fonction helper pour vérifier le rôle et les permissions de l'utilisateur"""
    if not hasattr(request.user, 'role'):
        messages.error(request, "Profil utilisateur non configuré.")
        return False
    
    if request.user.role not in roles_autorises:
        messages.error(request, message_erreur)
        return False
    
    return True



@login_required
def changer_mot_de_passe(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important!
            messages.success(request, 'Votre mot de passe a été mis à jour avec succès!')
            return redirect('tableau_bord')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'tableau_bord/changer_mot_de_passe.html', {'form': form})


@login_required
def redirection_tableau_bord(request):
    """Redirige l'utilisateur vers le tableau de bord approprié selon son rôle"""
    if request.user.is_authenticated:
        # Utilisez le même champ que partout ailleurs (role ou profil_type)
        if hasattr(request.user, 'role'):
            if request.user.role == 'superviseur':
                return redirect('tableau_bord_superviseur')
            elif request.user.role == 'gestionnaire':
                return redirect('tableau_bord_gestionnaire')
            elif request.user.role == 'admin_technique':
                return redirect('tableau_bord_admin_technique')
            elif request.user.role == 'personnel':
                return redirect('tableau_bord_personnel')
    
    # Fallback si aucun rôle n'est détecté
    return redirect('connexion')
    
@login_required
def tableau_bord_personnel(request):
    """Tableau de bord pour le personnel"""
    # Vérification du rôle avec l'attribut 'role' au lieu de 'profil_type'
    if not hasattr(request.user, 'role'):
        messages.error(request, "Profil utilisateur non configuré.")
        return redirect('accueil')
    
    if request.user.role != Utilisateur.EST_PERSONNEL:
        messages.error(request, "Accès réservé au personnel.")
        return redirect('redirection_tableau_bord')
    
    # Votre logique métier ici
    context = {
        'utilisateur': request.user,
        'titre': 'Tableau de bord - Personnel'
    }
    return render(request, 'tableau_bord/personnel.html', context)




@login_required
def tableau_bord_admin_technique(request):
    if request.user.role == 'admin_technique':
        return HttpResponseForbidden("Accès non autorisé")
    
    context = {
        'titre': 'Administrateur Technique'
    }
    return render(request, 'tableau_bord/admin_technique/accueil.html', context)
@login_required
def tableau_bord_superviseur(request):
    if request.user.role == 'superviseur':
        return HttpResponseForbidden("Accès non autorisé")
    
    # Statistiques
    total_personnel = Utilisateur.objects.filter(profil_type='personnel').count()
    total_postes = Poste.objects.count()
    postes_actifs = Poste.objects.filter(est_actif=True).count()
    
    # Calcul de la moyenne d'adéquation
    moyenne_adequation = CalculAdequation.objects.aggregate(
        Avg('score_adequation')
    )['score_adequation__avg'] or 0
    
    # Récupérer un utilisateur et un poste pour la démonstration IA
    utilisateur_demo = Utilisateur.objects.filter(profil_type='personnel', est_actif=True).first()
    poste_demo = Poste.objects.filter(est_actif=True).first()
    
    context = {
        'total_personnel': total_personnel,
        'total_postes': total_postes,
        'postes_actifs': postes_actifs,
        'moyenne_adequation': round(moyenne_adequation, 2),
        'utilisateur_demo': utilisateur_demo,  # ← AJOUTEZ CETTE LIGNE
        'poste_demo': poste_demo,  # ← AJOUTEZ CETTE LIGNE
    }
    
    return render(request, 'tableau_bord/superviseur/accueil.html', context)

@login_required
def tableau_bord_gestionnaire(request):
    if request.user.role == 'gestionnaire':
        return HttpResponseForbidden("Accès non autorisé")
    
    # Statistiques de base - CORRIGEZ ICI
    total_personnel = Utilisateur.objects.filter(profil_type='personnel').count()  # profil_type au lieu de type_utilisateur
    total_postes = Poste.objects.count()
    
    # Opérations en attente de validation
    operations_attente = OperationValidation.objects.filter(
        initie_par=request.user,
        statut='en_attente'
    ).count()
    
    # Opérations approuvées/rejetées
    operations_approuvees = OperationValidation.objects.filter(
        initie_par=request.user,
        statut='approuve'
    ).count()
    
    operations_rejetees = OperationValidation.objects.filter(
        initie_par=request.user,
        statut='rejete'
    ).count()
    
    context = {
        'total_personnel': total_personnel,
        'total_postes': total_postes,
        'operations_attente': operations_attente,
        'operations_approuvees': operations_approuvees,
        'operations_rejetees': operations_rejetees,
    }
    return render(request, 'tableau_bord/gestionnaire/accueil.html', context)

@login_required
def modifier_mot_de_passe_personnel(request):
    if request.user.role == 'personnel':
        return HttpResponseForbidden("Accès non autorisé")
    
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important pour maintenir la connexion
            messages.success(request, 'Votre mot de passe a été modifié avec succès!')
            return redirect('tableau_bord_personnel')
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'tableau_bord/personnel/modifier_mot_de_passe.html', {'form': form})