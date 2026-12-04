from rest_framework import serializers
from .models import Avaliacao, Redacao, Tema


class TemaSerializer(serializers.ModelSerializer):
    professor_nome = serializers.CharField(source='professor.nome', read_only=True)

    class Meta:
        model = Tema
        fields = [
            'id', 'titulo', 'data_entrega', 'professor',
            'professor_nome', 'criado_em', 'atualizado_em',
        ]
        read_only_fields = ['professor', 'criado_em', 'atualizado_em']


class AvaliacaoSerializer(serializers.ModelSerializer):
    aluno_nome = serializers.CharField(source='redacao.aluno.nome', read_only=True)
    tema_titulo = serializers.CharField(source='redacao.tema.titulo', read_only=True)

    class Meta:
        model = Avaliacao
        fields = [
            'id', 'redacao', 'professor', 'aluno_nome', 'tema_titulo',
            'c1', 'c2', 'c3', 'c4', 'c5', 'nota_final',
            'feedback_IA', 'feedback_professor', 'criado_em', 'atualizado_em',
        ]
        read_only_fields = fields


class RedacaoSerializer(serializers.ModelSerializer):
    avaliacao = serializers.SerializerMethodField()
    status_label = serializers.SerializerMethodField()
    aluno_nome = serializers.CharField(source='aluno.nome', read_only=True)
    tema_titulo = serializers.CharField(source='tema.titulo', read_only=True)
    professor_nome = serializers.CharField(
        source='assinatura.plano.professor.nome', read_only=True,
    )

    def get_avaliacao(self, redacao):
        avaliacao = getattr(redacao, 'avaliacao', None)
        if avaliacao is None or not avaliacao.ativo:
            return None
        return AvaliacaoSerializer(avaliacao).data

    def get_status_label(self, redacao):
        if redacao.status == 'ENVIADA':
            return 'Aguardando avaliação'
        return redacao.get_status_display()

    class Meta:
        model = Redacao
        fields = [
            'id', 'aluno', 'aluno_nome', 'tema', 'tema_titulo',
            'texto_redacao', 'status', 'status_label', 'criado_em', 'avaliacao',
            'assinatura', 'professor_nome',
        ]
        read_only_fields = ['aluno', 'status', 'criado_em']


class NotaEnemField(serializers.IntegerField):

    def __init__(self, **kwargs):
        kwargs.setdefault('min_value', 0)
        kwargs.setdefault('max_value', 200)
        super().__init__(**kwargs)

    def to_internal_value(self, data):
        valor = super().to_internal_value(data)
        if valor % 40 != 0:
            raise serializers.ValidationError('A nota deve ser múltipla de 40 (0 a 200).')
        return valor


class AvaliacaoCorrecaoSerializer(serializers.Serializer):

    c1 = NotaEnemField()
    c2 = NotaEnemField()
    c3 = NotaEnemField()
    c4 = NotaEnemField()
    c5 = NotaEnemField()
    feedback_professor = serializers.CharField(
        required=False,
        allow_blank=True,
        default='',
    )
