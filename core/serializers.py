from rest_framework import serializers
from .models import Usuario, Endereco, Escola, Turma
from .common_serializer import CommonSerializer

class UsuarioSerializer(CommonSerializer):
    class Meta:
        model = Usuario
        # Somamos os campos padrão do CommonModel com os específicos do Usuario
        fields = CommonSerializer.Meta.fields + ['username', 'first_name', 'last_name', 'email', 'tipoUsuario', 'matricula', 'telefone']

class EnderecoSerializer(CommonSerializer):
    class Meta:
        model = Endereco
        fields = '__all__'

class EscolaSerializer(CommonSerializer):
    endereco = EnderecoSerializer(read_only=True)
    
    class Meta:
        model = Escola
        # Somamos os campos padrão com os da Escola
        fields = CommonSerializer.Meta.fields + ['nome', 'cnpj', 'telefone', 'email', 'endereco']

class TurmaSerializer(CommonSerializer):
    qtd_alunos = serializers.SerializerMethodField()

    class Meta:
        model = Turma
        fields = CommonSerializer.Meta.fields + ['codigoTurma', 'escola', 'professor', 'alunos', 'qtd_alunos']
        
    def get_qtd_alunos(self, obj):
        return obj.alunos.count()
