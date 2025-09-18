from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseForbidden, JsonResponse
from django.contrib import messages
from django.views.decorators.http import require_POST
import json
from decision_intelligente.encoders import CustomJSONEncoder
from gestion_utilisateurs.models import Utilisateur, OperationValidation, HistoriqueUtilisateur
from gestion_postes.models import Poste
from gestion_utilisateurs.forms import UtilisateurForm
from gestion_postes.forms import PosteForm
from decision_intelligente.encoders import CustomJSONEncoder















@login_required
@user_passes_test(lambda u: u.est_gestionnaire)
def gestion_utilisateurs(request):
    utilisateurs = Utilisateur.objects.all()
    form = UtilisateurForm()
    
    if request.method == 'POST':
        form = UtilisateurForm(request.POST)
        if form.is_valid():
            try:
                # Créer l'utilisateur
                utilisateur = form.save(commit=False)
                
                # Définir un mot de passe par défaut (vous pouvez le personnaliser)
                password = "password123"  # À remplacer par une logique plus sécurisée
                utilisateur.set_password(password)
                
                utilisateur.save()
                
                # Créer l'entrée d'historique avec l'encodeur personnalisé
                HistoriqueUtilisateur.objects.create(
                    utilisateur=utilisateur,
                    action=HistoriqueUtilisateur.ACTION_CREATION,
                    details=json.loads(json.dumps(
                        form.cleaned_data, 
                        cls=CustomJSONEncoder, 
                        ensure_ascii=False
                    )),
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT')
                )
                
                messages.success(request, f"Utilisateur {utilisateur.username} créé avec succès!")
                return redirect('gestion_utilisateurs')
                
            except Exception as e:
                messages.error(request, f"Erreur lors de la création: {str(e)}")
        else:
            messages.error(request, "Veuillez corriger les erreurs du formulaire.")
    
    context = {
        'utilisateurs': utilisateurs,
        'form': form,
    }
    return render(request, 'tableau_bord/gestionnaire/gestion_utilisateurs.html', context)

@login_required
def gestion_postes(request):
    if request.user.profil_type != 'gestionnaire':
        return HttpResponseForbidden("Accès non autorisé")
    
    postes = Poste.objects.all()
    form = PosteForm()
    
    if request.method == 'POST':
        form = PosteForm(request.POST)
        if form.is_valid():
            OperationValidation.objects.create(
                type_operation='creation_poste',
                donnees=json.dumps(form.cleaned_data),
                statut='en_attente',
                initie_par=request.user
            )
            messages.success(request, 'Demande de création de poste envoyée pour validation')
            return redirect('gestion_postes_gestionnaire')
    
    context = {
        'postes': postes,
        'form': form
    }
    return render(request, 'tableau_bord/gestionnaire/gestion_postes.html', context)

@login_required
def historique_operations(request):
    if request.user.profil_type != 'gestionnaire':
        return HttpResponseForbidden("Accès non autorisé")
    
    operations = OperationValidation.objects.filter(initie_par=request.user).order_by('-date_creation')
    
    context = {
        'operations': operations
    }
    return render(request, 'tableau_bord/gestionnaire/historique_operations.html', context)

@login_required
def profil_gestionnaire(request):
    if request.user.profil_type != 'gestionnaire':
        return HttpResponseForbidden("Accès non autorisé")
    
    utilisateur = request.user
    
    if request.method == 'POST':
        # Logique de modification du profil
        pass
    
    context = {
        'utilisateur': utilisateur
    }
    return render(request, 'tableau_bord/gestionnaire/profil.html', context)

@login_required
def detail_operation(request, operation_id):
    if request.user.profil_type != 'gestionnaire':
        return HttpResponseForbidden("Accès non autorisé")
    
    operation = get_object_or_404(OperationValidation, id=operation_id, initie_par=request.user)
    
    context = {
        'operation': operation
    }
    return render(request, 'tableau_bord/gestionnaire/detail_operation.html', context)

@login_required
@require_POST
def modifier_utilisateur(request, utilisateur_id):
    if request.user.profil_type != 'gestionnaire':
        return HttpResponseForbidden("Accès non autorisé")
    
    utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
    form = UtilisateurForm(request.POST, instance=utilisateur)
    
    if form.is_valid():
        OperationValidation.objects.create(
            type_operation='modification_utilisateur',
            donnees=json.dumps({
                'utilisateur_id': utilisateur.id,
                **form.cleaned_data
            }),
            statut='en_attente',
            initie_par=request.user
        )
        messages.success(request, 'Demande de modification envoyée pour validation')
    
    return redirect('gestion_utilisateurs_gestionnaire')

@login_required
@require_POST
def supprimer_utilisateur(request, utilisateur_id):
    if request.user.profil_type != 'gestionnaire':
        return HttpResponseForbidden("Accès non autorisé")
    
    utilisateur = get_object_or_404(Utilisateur, id=utilisateur_id)
    
    OperationValidation.objects.create(
        type_operation='suppression_utilisateur',
        donnees=json.dumps({
            'utilisateur_id': utilisateur.id,
            'utilisateur_nom': f"{utilisateur.prenom} {utilisateur.nom}"
        }),
        statut='en_attente',
        initie_par=request.user
    )
    messages.success(request, 'Demande de suppression envoyée pour validation')
    
    return redirect('gestion_utilisateurs_gestionnaire')

# API pour le rafraîchissement automatique
@login_required
def stats_gestionnaire_api(request):
    if request.user.profil_type != 'gestionnaire':
        return JsonResponse({'error': 'Non autorisé'}, status=403)
    
    data = {
        'total_personnel': Utilisateur.objects.filter(profil_type='personnel').count(),
        'total_postes': Poste.objects.count(),
        'operations_attente': OperationValidation.objects.filter(
            initie_par=request.user, statut='en_attente').count(),
        'operations_approuvees': OperationValidation.objects.filter(
            initie_par=request.user, statut='approuve').count(),
        'operations_rejetees': OperationValidation.objects.filter(
            initie_par=request.user, statut='rejete').count(),
    }
    return JsonResponse(data)

def supprimer_poste(request, poste_id):
    poste = get_object_or_404(Poste, id=poste_id)
    
    if request.method == 'POST':
        poste.delete()
        return redirect('gestion_postes') 
    
    
    
@login_required
@user_passes_test(lambda u: u.est_gestionnaire)
def supprimer_poste(request, poste_id):
    poste = get_object_or_404(Poste, id=poste_id)
    
    if request.method == 'POST':
        poste.delete()
        return redirect('gestion_postes')
    
    # Si ce n'est pas une requête POST, rediriger
    return redirect('gestion_postes')

@login_required
@user_passes_test(lambda u: u.est_gestionnaire)
def modifier_poste(request, poste_id):
    poste = get_object_or_404(Poste, id=poste_id)
    
    if request.method == 'POST':
        form = PosteForm(request.POST, instance=poste)
        if form.is_valid():
            form.save()
            return redirect('gestion_postes')
    else:
        form = PosteForm(instance=poste)
    
    return render(request, 'tableau_bord/gestionnaire/modifier_poste.html', {
        'form': form,
        'poste': poste
    })