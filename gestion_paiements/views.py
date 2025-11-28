"""Vues principales pour la gestion des paiements."""

from django.contrib import messages
from django.db.models import Count, Sum
from django.shortcuts import redirect, render, get_object_or_404
from django.utils import timezone

from .forms import EtudiantForm, PaiementForm, FraisForm, TrancheForm
from .models import Etudiant, Faculte, Frais, Paiement, Tranche


def accueil(request):
    stats = {
        'nb_facultes': Faculte.objects.count(),
        'nb_etudiants': Etudiant.objects.count(),
        'montant_total': Paiement.objects.aggregate(total=Sum('montant_paye'))['total'] or 0,
        'nb_frais': Frais.objects.count(),
    }
    derniers_paiements = (
        Paiement.objects.select_related('etudiant', 'tranche__frais')
        .order_by('-date_paiement')[:5]
    )

    return render(
        request,
        'gestion_paiements/accueil.html',
        {
            'stats': stats,
            'derniers_paiements': derniers_paiements,
        },
    )


def tableau_de_bord(request):
    total_paiements = Paiement.objects.aggregate(total=Sum('montant_paye'))['total'] or 0
    total_etudiants = Etudiant.objects.count()
    total_tranches = Tranche.objects.count()

    derniers_paiements = (
        Paiement.objects.select_related('etudiant', 'tranche__frais')
        .order_by('-date_paiement')[:10]
    )

    context = {
        'total_paiements': total_paiements,
        'total_etudiants': total_etudiants,
        'total_tranches': total_tranches,
        'derniers_paiements': derniers_paiements,
        'frais': Frais.objects.prefetch_related('tranches').all(),
    }

    return render(request, 'gestion_paiements/tableau_de_bord.html', context)


def faculte_list(request):
    facultes = Faculte.objects.annotate(nb_etudiants=Count('etudiants'))
    return render(
        request,
        'gestion_paiements/faculte_list.html',
        {'facultes': facultes},
    )


def etudiant_list(request):
    etudiants = (
        Etudiant.objects.select_related('faculte')
        .annotate(nb_paiements=Count('paiements'))
        .order_by('nom', 'prenom')
    )

    if request.method == 'POST':
        form = EtudiantForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Étudiant enregistré avec succès.")
            return redirect('gestion_paiements:etudiants')
        messages.error(request, "Veuillez corriger les erreurs du formulaire.")
    else:
        form = EtudiantForm()

    return render(
        request,
        'gestion_paiements/etudiant_list.html',
        {'etudiants': etudiants, 'form': form},
    )


def etudiant_update(request, pk):
    """Modifier un étudiant existant."""
    etudiant = get_object_or_404(Etudiant, pk=pk)
    if request.method == 'POST':
        form = EtudiantForm(request.POST, instance=etudiant)
        if form.is_valid():
            form.save()
            messages.success(request, "Étudiant modifié avec succès.")
            return redirect('gestion_paiements:etudiants')
        messages.error(request, "Veuillez corriger les erreurs du formulaire.")
    else:
        form = EtudiantForm(instance=etudiant)

    return render(
        request,
        'gestion_paiements/etudiant_form.html',
        {'form': form, 'etudiant': etudiant},
    )


def etudiant_delete(request, pk):
    """Confirmation et suppression d'un étudiant.

    GET : affiche une page de confirmation.
    POST: supprime l'étudiant et redirige vers la liste.
    """
    etudiant = get_object_or_404(Etudiant, pk=pk)
    if request.method == 'POST':
        # Sécurité: empêcher la suppression si des paiements existent
        if etudiant.paiements.exists():
            nb = etudiant.paiements.count()
            messages.error(
                request,
                f"Suppression impossible: {nb} paiement(s) sont liés à cet étudiant. Supprimez d'abord les paiements ou réassignez-les.",
            )
            return redirect('gestion_paiements:etudiants')
        etudiant.delete()
        messages.success(request, 'Étudiant supprimé avec succès.')
        return redirect('gestion_paiements:etudiants')

    return render(
        request,
        'gestion_paiements/etudiant_confirm_delete.html',
        {'etudiant': etudiant},
    )


def etudiant_delete_with_payments(request, pk):
    """Supprimer un étudiant ainsi que tous ses paiements (avec confirmation explicite)."""
    etudiant = get_object_or_404(Etudiant, pk=pk)
    if request.method == 'POST':
        count = etudiant.paiements.count()
        # Suppression des paiements liés puis de l'étudiant
        etudiant.paiements.all().delete()
        etudiant.delete()
        messages.success(request, f"Étudiant et {count} paiement(s) supprimés avec succès.")
        return redirect('gestion_paiements:etudiants')

    return render(
        request,
        'gestion_paiements/etudiant_confirm_delete_with_paiements.html',
        {'etudiant': etudiant, 'nb_paiements': etudiant.paiements.count()},
    )


def frais_list(request):
    frais = Frais.objects.prefetch_related('tranches').all()
    return render(
        request,
        'gestion_paiements/frais_list.html',
        {'frais': frais},
    )


def paiement_list(request):
    paiements = (
        Paiement.objects.select_related('etudiant', 'tranche__frais')
        .order_by('-date_paiement')
    )
    total_encaisse = paiements.aggregate(total=Sum('montant_paye'))['total'] or 0
    return render(
        request,
        'gestion_paiements/paiement_list.html',
        {'paiements': paiements, 'total_encaisse': total_encaisse},
    )


def paiement_create(request):
    """Afficher et traiter le formulaire d'ajout d'un paiement."""
    if request.method == 'POST':
        form = PaiementForm(request.POST)
        if form.is_valid():
            paiement = form.save(commit=False)
            if timezone.is_naive(paiement.date_paiement):
                paiement.date_paiement = timezone.make_aware(paiement.date_paiement)
            paiement.save()
            messages.success(request, 'Paiement enregistré avec succès.')
            return redirect('gestion_paiements:paiements')
    else:
        form = PaiementForm(initial={'date_paiement': timezone.now()})

    return render(request, 'gestion_paiements/paiement_form.html', {'form': form})


def paiement_update(request, pk):
    paiement = get_object_or_404(Paiement, pk=pk)
    if request.method == 'POST':
        form = PaiementForm(request.POST, instance=paiement)
        if form.is_valid():
            form.save()
            messages.success(request, 'Paiement modifié avec succès.')
            return redirect('gestion_paiements:paiements')
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        form = PaiementForm(instance=paiement)
    return render(request, 'gestion_paiements/paiement_form.html', {'form': form})


def paiement_delete(request, pk):
    paiement = get_object_or_404(Paiement, pk=pk)
    if request.method == 'POST':
        paiement.delete()
        messages.success(request, 'Paiement supprimé avec succès.')
        return redirect('gestion_paiements:paiements')
    return render(request, 'gestion_paiements/paiement_confirm_delete.html', {'paiement': paiement})


def frais_update(request, pk):
    frais = get_object_or_404(Frais, pk=pk)
    if request.method == 'POST':
        form = FraisForm(request.POST, instance=frais)
        if form.is_valid():
            form.save()
            messages.success(request, 'Frais modifiés avec succès.')
            return redirect('gestion_paiements:frais')
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        form = FraisForm(instance=frais)
    return render(request, 'gestion_paiements/frais_form.html', {'form': form, 'frais': frais})


def frais_delete(request, pk):
    frais = get_object_or_404(Frais, pk=pk)
    if request.method == 'POST':
        frais.delete()
        messages.success(request, 'Frais supprimés avec succès.')
        return redirect('gestion_paiements:frais')
    return render(request, 'gestion_paiements/frais_confirm_delete.html', {'frais': frais})


def tranche_update(request, pk):
    tranche = get_object_or_404(Tranche, pk=pk)
    if request.method == 'POST':
        form = TrancheForm(request.POST, instance=tranche)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tranche modifiée avec succès.')
            return redirect('gestion_paiements:frais')
        messages.error(request, 'Veuillez corriger les erreurs du formulaire.')
    else:
        form = TrancheForm(instance=tranche)
    return render(request, 'gestion_paiements/tranche_form.html', {'form': form, 'tranche': tranche})


def tranche_delete(request, pk):
    tranche = get_object_or_404(Tranche, pk=pk)
    if request.method == 'POST':
        tranche.delete()
        messages.success(request, 'Tranche supprimée avec succès.')
        return redirect('gestion_paiements:frais')
    return render(request, 'gestion_paiements/tranche_confirm_delete.html', {'tranche': tranche})
