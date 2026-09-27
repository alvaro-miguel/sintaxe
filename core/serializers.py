from rest_framework import serializers
from .models import Usuario, Endereco, Escola, Turma

class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nome', 'email', 'tipo_usuario', 'telefone', 'ativo']

class EnderecoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Endereco
        fields = '__all__'

class EscolaSerializer(serializers.ModelSerializer):
    endereco = EnderecoSerializer(read_only=True)
    
    class Meta:
        model = Escola
        fields = ['id', 'nome', 'cnpj', 'telefone', 'email', 'endereco', 'ativo']

class TurmaSerializer(serializers.ModelSerializer):

    class Meta:
        model = Turma
        fields = ['id', 'codigo_turma', 'escola', 'professor', 'alunos', 'qtd_alunos', 'ativo']
