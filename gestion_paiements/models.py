"""ORM models reflétant le schéma MySQL existant."""

from django.db import models


class Faculte(models.Model):
    id_faculte = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=50, unique=True)

    class Meta:
        managed = False
        db_table = 'faculte'
        ordering = ['nom']

    def __str__(self) -> str:
        return self.nom


class Etudiant(models.Model):
    id_etudiant = models.AutoField(primary_key=True)
    matricule = models.CharField(max_length=20, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100, blank=True, null=True)
    faculte = models.ForeignKey(
        Faculte,
        models.DO_NOTHING,
        db_column='id_faculte',
        related_name='etudiants',
    )
    date_naissance = models.DateField(blank=True, null=True)
    email = models.CharField(max_length=150, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'etudiant'
        ordering = ['nom', 'prenom']

    def __str__(self) -> str:
        return f"{self.matricule} - {self.nom} {self.prenom or ''}".strip()


class Frais(models.Model):
    id_frais = models.AutoField(primary_key=True)
    description = models.CharField(max_length=200)
    montant_total = models.DecimalField(max_digits=10, decimal_places=2)
    nb_tranches = models.IntegerField(default=3)

    class Meta:
        managed = False
        db_table = 'frais'
        verbose_name_plural = 'Frais'

    def __str__(self) -> str:
        return self.description


class Tranche(models.Model):
    id_tranche = models.AutoField(primary_key=True)
    frais = models.ForeignKey(
        Frais,
        models.DO_NOTHING,
        db_column='id_frais',
        related_name='tranches',
    )
    numero_tranche = models.PositiveSmallIntegerField()
    montant = models.DecimalField(max_digits=10, decimal_places=2)
    echeance = models.DateField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tranche'
        unique_together = (('frais', 'numero_tranche'),)
        ordering = ['numero_tranche']

    def __str__(self) -> str:
        return f"{self.frais.description} - Tranche {self.numero_tranche}"


class Paiement(models.Model):
    id_paiement = models.AutoField(primary_key=True)
    etudiant = models.ForeignKey(
        Etudiant,
        models.DO_NOTHING,
        db_column='id_etudiant',
        related_name='paiements',
    )
    tranche = models.ForeignKey(
        Tranche,
        models.DO_NOTHING,
        db_column='id_tranche',
        related_name='paiements',
    )
    date_paiement = models.DateTimeField()
    montant_paye = models.DecimalField(max_digits=10, decimal_places=2)
    mode_paiement = models.CharField(max_length=50, blank=True, null=True)
    reference = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'paiement'
        ordering = ['-date_paiement']

    def __str__(self) -> str:
        return f"Paiement {self.id_paiement} - {self.etudiant.matricule}"
