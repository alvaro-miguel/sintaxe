from rest_framework import serializers
from .models import Usuario

class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nome', 'email', 'tipo_usuario', 'telefone', 'ativo', 'password']
        extra_kwargs = {
            'password': {'write_only': True, 'required': False}
        }
