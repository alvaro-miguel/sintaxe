from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import Usuario


class UsuarioCadastroSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
    )

    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nome', 'email', 'telefone', 'tipo_usuario', 'password']

    def validate_tipo_usuario(self, valor):
        opcoes = dict(Usuario.TIPO_USUARIO_CHOICES)
        if valor not in opcoes:
            raise serializers.ValidationError('Tipo de usuário inválido.')
        return valor


class UsuarioPerfilSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False,
        validators=[validate_password],
    )
    is_aluno = serializers.BooleanField(read_only=True)
    is_professor = serializers.BooleanField(read_only=True)

    class Meta:
        model = Usuario
        fields = [
            'id', 'username', 'nome', 'email', 'telefone',
            'tipo_usuario', 'ativo', 'is_aluno', 'is_professor', 'password',
        ]
        read_only_fields = ['tipo_usuario', 'ativo']

    def update(self, instance, validated_data):
        senha = validated_data.pop('password', None)
        instance = super().update(instance, validated_data)

        if senha:
            instance.set_password(senha)
            instance.save()

        return instance


UsuarioSerializer = UsuarioCadastroSerializer
