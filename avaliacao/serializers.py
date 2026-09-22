from rest_framework import serializers
from .models import Tema, Redacao, Avaliacao
from core.common_serializer import CommonSerializer

class TemaSerializer(CommonSerializer):
    class Meta:
        model = Tema
        fields = '__all__'

class AvaliacaoSerializer(CommonSerializer):
    class Meta:
        model = Avaliacao
        fields = '__all__'

class RedacaoSerializer(CommonSerializer):
    avaliacao = AvaliacaoSerializer(read_only=True)
    
    class Meta:
        model = Redacao
        fields = CommonSerializer.Meta.fields + ['aluno', 'tema', 'textoRedacao', 'status', 'dataEnvio', 'avaliacao']
