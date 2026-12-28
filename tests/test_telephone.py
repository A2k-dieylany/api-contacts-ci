import pytest
from rest_framework import serializers

from contacts.serializers import ContactSerializer


@pytest.mark.parametrize("numero", ["------", "((((((", "+ - - - -"])
def test_telephone_sans_chiffres_refuse(numero):
    with pytest.raises(serializers.ValidationError):
        ContactSerializer().validate_telephone(numero)
