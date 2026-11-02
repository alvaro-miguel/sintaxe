from decimal import Decimal

from rest_framework import serializers

from .models import Assinatura, Plano


class AssinaturaSerializer(serializers.ModelSerializer):
    plano_nome = serializers.CharField(source='plano.nome_plano', read_only=True)
    professor_nome = serializers.CharField(source='plano.professor.nome', read_only=True)

    class Meta:
        model = Assinatura
        fields = [
            'id', 'plano', 'plano_nome', 'professor_nome', 'aluno',
            'saldo_redacoes', 'redacoes_enviadas', 'is_valid', 'ativo',
            'criado_em',
        ]
        read_only_fields = [
            'aluno', 'saldo_redacoes', 'redacoes_enviadas',
            'is_valid', 'ativo', 'criado_em',
        ]


class PlanoSerializer(serializers.ModelSerializer):
    professor_nome = serializers.CharField(source='professor.nome', read_only=True)

    class Meta:
        model = Plano
        fields = [
            'id', 'professor', 'professor_nome', 'nome_plano', 'valor',
            'num_redacoes', 'num_assinantes', 'is_free', 'criado_em',
        ]
        read_only_fields = [
            'professor', 'num_assinantes', 'is_free', 'criado_em',
        ]
        extra_kwargs = {
            'nome_plano': {'allow_blank': False, 'max_length': 255},
            'valor': {'min_value': Decimal('0.00')},
            'num_redacoes': {'min_value': 1},
        }
