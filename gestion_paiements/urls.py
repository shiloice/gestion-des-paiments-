"""Routes de l'application gestion_paiements."""

from django.urls import path

from . import views

app_name = 'gestion_paiements'

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('tableau-de-bord/', views.tableau_de_bord, name='tableau_de_bord'),
    path('facultes/', views.faculte_list, name='facultes'),
    path('etudiants/', views.etudiant_list, name='etudiants'),
    path('etudiants/<int:pk>/modifier/', views.etudiant_update, name='etudiant_modifier'),
    path('frais/', views.frais_list, name='frais'),
    path('paiements/', views.paiement_list, name='paiements'),
    path('paiements/ajouter/', views.paiement_create, name='paiement_ajouter'),
    path('etudiants/<int:pk>/supprimer/', views.etudiant_delete, name='etudiant_supprimer'),
    path('etudiants/<int:pk>/supprimer-avec-paiements/', views.etudiant_delete_with_payments, name='etudiant_supprimer_avec_paiements'),
    # Paiements edit/delete
    path('paiements/<int:pk>/modifier/', views.paiement_update, name='paiement_modifier'),
    path('paiements/<int:pk>/supprimer/', views.paiement_delete, name='paiement_supprimer'),
    # Frais edit/delete
    path('frais/<int:pk>/modifier/', views.frais_update, name='frais_modifier'),
    path('frais/<int:pk>/supprimer/', views.frais_delete, name='frais_supprimer'),
    # Tranche edit/delete
    path('tranches/<int:pk>/modifier/', views.tranche_update, name='tranche_modifier'),
    path('tranches/<int:pk>/supprimer/', views.tranche_delete, name='tranche_supprimer'),
]
