from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponseForbidden, JsonResponse
from django.views.decorators.http import require_POST
from .models import Utilisateur
from .forms import FormulaireCreationUtilisateur, FormulaireModificationUtilisateur
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.urls import reverse
from django.views.decorators.csrf import csrf_protect

# Fonctions de vérification des rôles (CORRIGÉES)
def est_superviseur(utilisateur):
    return utilisateur.is_authenticated and utilisateur.role == Utilisateur.EST_SUPERVISEUR

def est_gestionnaire(utilisateur):
    return utilisateur.is_authenticated and utilisateur.role == Utilisateur.EST_GESTIONNAIRE

def est_admin_technique(utilisateur):
    return utilisateur.is_authenticated and utilisateur.role == Utilisateur.EST_ADMIN_TECHNIQUE

def est_superviseur_ou_gestionnaire(utilisateur):
    return utilisateur.is_authenticated and utilisateur.role in [Utilisateur.EST_SUPERVISEUR, Utilisateur.EST_GESTIONNAIRE]

def est_superviseur_ou_gestionnaire_ou_admin(utilisateur):
    return utilisateur.is_authenticated and utilisateur.role in [Utilisateur.EST_SUPERVISEUR, Utilisateur.EST_GESTIONNAIRE, Utilisateur.EST_ADMIN_TECHNIQUE]

# Vues
def accueil(request):
    """Page d'accueil qui redirige vers la connexion ou le tableau de bord"""
    if request.user.is_authenticated:
        # Rediriger vers le tableau de bord approprié
        if request.user.role == Utilisateur.EST_PERSONNEL:
            return redirect('tableau_bord_personnel')
        elif request.user.role == Utilisateur.EST_ADMIN_TECHNIQUE:
            return redirect('tableau_bord_admin_technique')
        elif request.user.role == Utilisateur.EST_SUPERVISEUR:
            return redirect('tableau_bord_superviseur')
        elif request.user.role == Utilisateur.EST_GESTIONNAIRE:
            return redirect('tableau_bord_gestionnaire')
        else:
            return redirect('tableau_bord_personnel')
    else:
        return render(request, 'gestion_utilisateurs/connexion.html')
    
@csrf_protect
def vue_connexion(request):
    if request.user.is_authenticated:
        return redirect('accueil')
        
    if request.method == 'POST':
        email = request.POST.get('email')
        mot_de_passe = request.POST.get('mot_de_passe')
        utilisateur = authenticate(request, username=email, password=mot_de_passe)
        
        if utilisateur is not None:
            login(request, utilisateur)
            # Redirection en fonction du rôle
            if utilisateur.role == Utilisateur.EST_PERSONNEL:
                return redirect('tableau_bord_personnel')
            elif utilisateur.role == Utilisateur.EST_ADMIN_TECHNIQUE:
                return redirect('tableau_bord_admin_technique')
            elif utilisateur.role == Utilisateur.EST_SUPERVISEUR:
                return redirect('tableau_bord_superviseur')
            elif utilisateur.role == Utilisateur.EST_GESTIONNAIRE:
                return redirect('tableau_bord_gestionnaire')
            else:
                return redirect('accueil')
        else:
            messages.error(request, 'Email ou mot de passe incorrect.')
    
    return render(request, 'gestion_utilisateurs/connexion.html')

@login_required
@user_passes_test(est_superviseur_ou_gestionnaire_ou_admin)
def gestion_utilisateurs(request):
    utilisateurs = Utilisateur.objects.all().order_by('nom', 'prenom')
    form = FormulaireCreationUtilisateur()
    
    if request.method == 'POST':
        form = FormulaireCreationUtilisateur(request.POST)
        if form.is_valid():
            utilisateur = form.save()
            messages.success(request, f"L'utilisateur {utilisateur.prenom} {utilisateur.nom} a été créé avec succès.")
            return redirect('gestion_utilisateurs')
        else:
            messages.error(request, "Erreur lors de la création de l'utilisateur. Veuillez corriger les erreurs.")
    
    context = {
        'utilisateurs': utilisateurs,
        'form': form
    }
    return render(request, 'gestion_utilisateurs/gestion_utilisateurs.html', context)

@login_required
@user_passes_test(est_superviseur_ou_gestionnaire_ou_admin)
def modifier_utilisateur(request, id):
    utilisateur = get_object_or_404(Utilisateur, id=id)
    
    if request.method == 'POST':
        form = FormulaireModificationUtilisateur(request.POST, instance=utilisateur)
        if form.is_valid():
            form.save()
            messages.success(request, f"L'utilisateur {utilisateur.prenom} {utilisateur.nom} a été modifié avec succès.")
            return redirect('gestion_utilisateurs')
        else:
            messages.error(request, "Erreur lors de la modification de l'utilisateur.")
    else:
        form = FormulaireModificationUtilisateur(instance=utilisateur)
    
    context = {
        'form': form,
        'utilisateur': utilisateur
    }
    return render(request, 'gestion_utilisateurs/modifier_utilisateur.html', context)

@require_POST
@login_required
@user_passes_test(est_superviseur_ou_gestionnaire_ou_admin)
def changer_statut_utilisateur(request, id):
    utilisateur = get_object_or_404(Utilisateur, id=id)
    
    if request.POST.get('action') == 'bloquer':
        utilisateur.est_actif = False
        message = f"L'utilisateur {utilisateur.prenom} {utilisateur.nom} a été bloqué."
    elif request.POST.get('action') == 'debloquer':
        utilisateur.est_actif = True
        message = f"L'utilisateur {utilisateur.prenom} {utilisateur.nom} a été débloqué."
    else:
        return JsonResponse({'success': False, 'error': 'Action non valide'})
    
    utilisateur.save()
    messages.success(request, message)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'est_actif': utilisateur.est_actif})
    
    return redirect('gestion_utilisateurs')

@require_POST
@login_required
@user_passes_test(est_superviseur)
def supprimer_utilisateur(request, id):
    utilisateur = get_object_or_404(Utilisateur, id=id)
    
    if utilisateur == request.user:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
        return redirect('gestion_utilisateurs')
    
    nom_complet = f"{utilisateur.prenom} {utilisateur.nom}"
    utilisateur.delete()
    messages.success(request, f"L'utilisateur {nom_complet} a été supprimé avec succès.")
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    
    return redirect('gestion_utilisateurs')

@login_required
def profil_personnel(request):
    """Page de profil pour le personnel avec toutes ses informations"""
    utilisateur = request.user
    
    context = {
        'utilisateur': utilisateur,
    }
    
    return render(request, 'gestion_utilisateurs/profil_personnel.html', context)

@login_required
def modifier_mot_de_passe(request):
    """Modification du mot de passe pour le personnel"""
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Votre mot de passe a été modifié avec succès!')
            return redirect('profil_personnel')
        else:
            messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
    else:
        form = PasswordChangeForm(request.user)
    
    return render(request, 'gestion_utilisateurs/modifier_mot_de_passe.html', {'form': form})

def vue_deconnexion(request):
    logout(request)
    messages.success(request, 'Vous avez été déconnecté avec succès.')
    return redirect('connexion')

def changement_mot_de_passe(request):
    """Alias pour modifier_mot_de_passe pour consister la compatibilité des URLs"""
    return modifier_mot_de_passe(request)