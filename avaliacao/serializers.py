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
    # Ao retornar uma redação, já trazemos a avaliação dela junta, se existir
    avaliacao = AvaliacaoSerializer(read_only=True)
    
    class Meta:
        model = Redacao
        fields = ['id', 'aluno', 'tema', 'textoRedacao', 'status', 'dataEnvio', 'avaliacao']

