import uuid

from django.db import models


class ContactQuerySet(models.QuerySet):
    def rechercher(self, terme):
        """Nom, prénom ou email contenant le terme, ou groupe exact."""
        return self.filter(
            models.Q(nom__icontains=terme)
            | models.Q(prenom__icontains=terme)
            | models.Q(email__icontains=terme)
            | models.Q(groupe__iexact=terme)
        )


class Contact(models.Model):
    """Un contact professionnel de la PME (client, partenaire, fournisseur...)."""

    class Groupe(models.TextChoices):
        CLIENT = "CLIENT", "Client"
        PARTENAIRE = "PARTENAIRE", "Partenaire"
        FOURNISSEUR = "FOURNISSEUR", "Fournisseur"
        AUTRE = "AUTRE", "Autre"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100, blank=True)
    # Email facultatif, mais unique s'il est renseigné
    email = models.EmailField(unique=True, null=True, blank=True)
    telephone = models.CharField(max_length=30, blank=True)
    entreprise = models.CharField(max_length=150, blank=True)
    groupe = models.CharField(max_length=20, choices=Groupe.choices, default=Groupe.AUTRE)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ContactQuerySet.as_manager()

    class Meta:
        db_table = "contacts"          # nom de table exigé par le ticket
        ordering = ["nom", "prenom"]

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}".strip()

    def __str__(self):
        return self.nom_complet
