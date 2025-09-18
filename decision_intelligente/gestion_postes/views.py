from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import HttpResponseForbidden, JsonResponse
from django.views.decorators.http import require_POST
from .models import Poste
from .forms import FormulaireCreationPoste, FormulaireModificationPoste
from gestion_utilisateurs.views import est_superviseur_ou_gestionnaire

@login_required
@user_passes_test(est_superviseur_ou_gestionnaire)
def gestion_postes(request):
    postes = Poste.objects.all().order_by('-date_creation')
    form = FormulaireCreationPoste()
    
    if request.method == 'POST':
        form = FormulaireCreationPoste(request.POST)
        if form.is_valid():
            poste = form.save(commit=False)
            poste.createur = request.user
            poste.save()
            messages.success(request, f"Le poste '{poste.intitule_poste}' a été créé avec succès.")
            return redirect('gestion_postes')
        else:
            messages.error(request, "Erreur lors de la création du poste. Veuillez corriger les erreurs.")
    
    context = {
        'postes': postes,
        'form': form
    }
    return render(request, 'gestion_postes/gestion_postes.html', context)

@login_required
@user_passes_test(est_superviseur_ou_gestionnaire)
def modifier_poste(request, id):
    poste = get_object_or_404(Poste, id=id)
    
    if request.method == 'POST':
        form = FormulaireModificationPoste(request.POST, instance=poste)
        if form.is_valid():
            form.save()
            messages.success(request, f"Le poste '{poste.intitule_poste}' a été modifié avec succès.")
            return redirect('gestion_postes')
        else:
            messages.error(request, "Erreur lors de la modification du poste.")
    else:
        form = FormulaireModificationPoste(instance=poste)
    
    context = {
        'form': form,
        'poste': poste
    }
    return render(request, 'gestion_postes/modifier_poste.html', context)

@require_POST
@login_required
@user_passes_test(est_superviseur_ou_gestionnaire)
def changer_statut_poste(request, id):
    poste = get_object_or_404(Poste, id=id)
    
    if request.POST.get('action') == 'bloquer':
        poste.est_actif = False
        message = f"Le poste '{poste.intitule_poste}' a été bloqué."
    elif request.POST.get('action') == 'debloquer':
        poste.est_actif = True
        message = f"Le poste '{poste.intitule_poste}' a été débloqué."
    else:
        return JsonResponse({'success': False, 'error': 'Action non valide'})
    
    poste.save()
    messages.success(request, message)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'est_actif': poste.est_actif})
    
    return redirect('gestion_postes')

@require_POST
@login_required
@user_passes_test(est_superviseur_ou_gestionnaire)
def supprimer_poste(request, id):
    poste = get_object_or_404(Poste, id=id)
    intitule = poste.intitule_poste
    poste.delete()
    messages.success(request, f"Le poste '{intitule}' a été supprimé avec succès.")
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    
    return redirect('gestion_postes')