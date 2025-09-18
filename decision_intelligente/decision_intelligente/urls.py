from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('gestion_utilisateurs.urls')),
    path('', include('gestion_postes.urls')),
    path('', include('tableau_bord.urls')),
    path('', include('calcul_adequation.urls')),
    path('ia/', include('calcul_adequation.urls')),
]