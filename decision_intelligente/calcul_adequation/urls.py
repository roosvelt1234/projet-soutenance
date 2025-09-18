from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard_ia, name='dashboard_ia'),
    path('adequation/<int:poste_id>/', views.calculer_adequation_view, name='calculer_adequation'),
    path('candidats-recommandes/<int:poste_id>/', views.candidats_recommandes, name='candidats_recommandes'),
]