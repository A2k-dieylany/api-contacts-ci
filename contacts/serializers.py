import re

from rest_framework import serializers

from .models import Contact

# Chiffres, espaces, +, -, parenthèses : ex. "+221 77 123 45 67"
FORMAT_TELEPHONE = re.compile(r"^\+?[0-9 ()\-]{6,20}$")
CHIFFRES_MIN_TELEPHONE = 6
LONGUEUR_MIN_NOM = 2


class ContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contact
        fields = ["id", "nom", "prenom", "email", "telephone", "entreprise",
                  "groupe", "notes", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]
        # On gère nous-mêmes l'unicité de l'email (insensible à la casse)
        extra_kwargs = {"email": {"validators": []}}

    def validate_nom(self, valeur):
        if len(valeur) < LONGUEUR_MIN_NOM:
            raise serializers.ValidationError(f"Le nom doit contenir au moins {LONGUEUR_MIN_NOM} caractères.")
        return valeur

    def validate_email(self, valeur):
        # Email vide -> NULL en base : plusieurs contacts sans email restent possibles
        if not valeur:
            return None
        valeur = valeur.lower()
        doublons = Contact.objects.filter(email__iexact=valeur)
        if self.instance is not None:          # en modification, on s'exclut soi-même
            doublons = doublons.exclude(pk=self.instance.pk)
        if doublons.exists():
            raise serializers.ValidationError("Un contact avec cet email existe déjà.")
        return valeur

    def validate_telephone(self, valeur):
        if not valeur:
            return valeur
        nombre_chiffres = sum(caractere.isdigit() for caractere in valeur)
        if not FORMAT_TELEPHONE.match(valeur) or nombre_chiffres < CHIFFRES_MIN_TELEPHONE:
            raise serializers.ValidationError(
                "Numéro invalide : au moins 6 chiffres ; espaces, +, - et parenthèses autorisés.")
        return valeur
class DetailErreurSerializer(serializers.Serializer):
    """Sert uniquement à la documentation : décrit le format des erreurs."""
    code = serializers.CharField()
    message = serializers.CharField()
    details = serializers.JSONField(allow_null=True)


class ErreurSerializer(serializers.Serializer):
    erreur = DetailErreurSerializer()

class ContactSerializerV2(ContactSerializer):
    """v2 : ajoute « nom_complet » (lecture seule). Toutes les validations v1 sont héritées."""

    nom_complet = serializers.CharField(
        read_only=True, help_text="Prénom et nom réunis (nouveauté v2)."
    )

    class Meta(ContactSerializer.Meta):
        fields = [*ContactSerializer.Meta.fields, "nom_complet"]


# Serializer utilisé par chaque version de l'API
SERIALIZERS_PAR_VERSION = {"v1": ContactSerializer, "v2": ContactSerializerV2}
