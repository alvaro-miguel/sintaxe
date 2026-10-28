from rest_framework import serializers
from .models import Assinatura, Plano

class AssinaturaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assinatura
        fields = ['id', 'plano', 'aluno', 'saldo_redacoes', 'redacoes_enviadas', 'is_valid', 'ativo', 'criado_em']


class PlanoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plano
        fields = ['id', 'professor', 'nome_plano', 'valor', 'num_redacoes', 'num_assinantes', 'is_free', 'ativo', 'criado_em']