"""Formulaires pour l'application gestion_paiements."""

from decimal import Decimal, InvalidOperation
from django import forms
from django.utils import timezone

from .models import Paiement, Etudiant, Tranche, Frais


class PaiementForm(forms.ModelForm):
    """Formulaire d'enregistrement d'un paiement."""
    date_paiement = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={
            'type': 'datetime-local',
            'class': 'form-control',
        }),
        required=True,
    )

    class Meta:
        model = Paiement
        fields = [
            'etudiant',
            'tranche',
            'date_paiement',
            'montant_paye',
            'mode_paiement',
            'reference',
        ]
        widgets = {
            'etudiant': forms.Select(attrs={'class': 'form-select'}),
            'tranche': forms.Select(attrs={'class': 'form-select'}),
            'montant_paye': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'mode_paiement': forms.TextInput(attrs={'class': 'form-control'}),
            'reference': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['etudiant'].label = 'Étudiant'
        self.fields['tranche'].label = 'Tranche'
        self.fields['montant_paye'].label = 'Montant payé'

    def clean_date_paiement(self):
        dt = self.cleaned_data.get('date_paiement')
        if dt and timezone.is_naive(dt):
            dt = timezone.make_aware(dt)
        return dt

    def clean_montant_paye(self):
        montant = self.cleaned_data.get('montant_paye')
        if montant is None:
            return montant
        try:
            montant = Decimal(montant)
        except InvalidOperation:
            raise forms.ValidationError("Montant invalide.")
        if montant <= 0:
            raise forms.ValidationError("Le montant doit être positif.")
        return montant

    def clean(self):
        cleaned = super().clean()
        tranche = cleaned.get('tranche')
        montant = cleaned.get('montant_paye')

        # Si aucun montant fourni, utiliser par défaut le montant de la tranche
        if tranche and (montant is None):
            try:
                cleaned['montant_paye'] = tranche.montant
                self.cleaned_data['montant_paye'] = tranche.montant
            except (AttributeError, Tranche.DoesNotExist):
                pass
        return cleaned


class EtudiantForm(forms.ModelForm):
    """Formulaire minimal d'ajout d'étudiant (utilisé par la liste d'étudiants)."""

    date_naissance = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=False,
    )

    class Meta:
        model = Etudiant
        fields = ['matricule', 'nom', 'prenom', 'faculte', 'date_naissance', 'email']
        widgets = {
            'matricule': forms.TextInput(attrs={'class': 'form-control'}),
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control'}),
            'faculte': forms.Select(attrs={'class': 'form-select'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['matricule'].label = 'Matricule'
        self.fields['date_naissance'].label = 'Date de naissance'


class FraisForm(forms.ModelForm):
    class Meta:
        model = Frais
        fields = ['description', 'montant_total', 'nb_tranches']
        widgets = {
            'description': forms.TextInput(attrs={'class': 'form-control'}),
            'montant_total': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'nb_tranches': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
        }


class TrancheForm(forms.ModelForm):
    class Meta:
        model = Tranche
        fields = ['frais', 'numero_tranche', 'montant', 'echeance']
        widgets = {
            'frais': forms.Select(attrs={'class': 'form-select'}),
            'numero_tranche': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'echeance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }
