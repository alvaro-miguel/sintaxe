from rest_framework import serializers
from .models import Tema, Redacao, Avaliacao

class TemaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tema
        fields = '__all__'

class AvaliacaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Avaliacao
        fields = '__all__'

class RedacaoSerializer(serializers.ModelSerializer):
    avaliacao = AvaliacaoSerializer(read_only=True)
    
    class Meta:
        model = Redacao
        fields = ['id', 'aluno', 'tema', 'texto_redacao', 'status', 'criado_em', 'avaliacao', 'assinatura']
