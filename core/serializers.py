from rest_framework import serializers
from .models import Usuario, Endereco, Escola, Turma

class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        # Não enviamos a senha ou dados sensíveis na API por padrão
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'tipoUsuario', 'matricula', 'telefone']

class EnderecoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Endereco
        fields = '__all__'

class EscolaSerializer(serializers.ModelSerializer):
    # Permite trazer os dados do endereço aninhados (ao invés de apenas o ID)
    endereco = EnderecoSerializer(read_only=True)
    
    class Meta:
        model = Escola
        fields = ['id', 'nome', 'cnpj', 'telefone', 'email', 'endereco']

class TurmaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Turma
        fields = '__all__'

