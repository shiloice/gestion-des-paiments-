"""Configuration de l'interface d'administration Django."""

from django.contrib import admin

from .models import Etudiant, Faculte, Frais, Paiement, Tranche


@admin.register(Faculte)
class FaculteAdmin(admin.ModelAdmin):
    list_display = ('id_faculte', 'nom')
    search_fields = ('nom',)


@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'nom', 'prenom', 'faculte')
    list_filter = ('faculte',)
    search_fields = ('matricule', 'nom', 'prenom', 'email')


@admin.register(Frais)
class FraisAdmin(admin.ModelAdmin):
    list_display = ('description', 'montant_total', 'nb_tranches')
    search_fields = ('description',)


@admin.register(Tranche)
class TrancheAdmin(admin.ModelAdmin):
    list_display = ('frais', 'numero_tranche', 'montant', 'echeance')
    list_filter = ('frais',)
    search_fields = ('frais__description',)


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = (
        'id_paiement',
        'etudiant',
        'tranche',
        'date_paiement',
        'montant_paye',
        'mode_paiement',
    )
    list_filter = ('mode_paiement', 'date_paiement')
    search_fields = (
        'reference',
        'etudiant__matricule',
        'etudiant__nom',
        'etudiant__prenom',
    )
