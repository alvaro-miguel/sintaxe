from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Tema, Redacao, Avaliacao
from .serializers import TemaSerializer, RedacaoSerializer, AvaliacaoSerializer
from .services import criar_tema, submeter_redacao, nota_IA, nota_professor


class IsProfessor(permissions.BasePermission):
    """Permite acesso apenas a usuários do tipo PROFESSOR."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.tipo_usuario == 'PROFESSOR')


class IsAluno(permissions.BasePermission):
    """Permite acesso apenas a usuários do tipo ALUNO."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.tipo_usuario == 'ALUNO')

    
class TemaViewSet(viewsets.ModelViewSet):
    # Otimização de banco: select_related para ForeignKey
    queryset = Tema.objects.select_related('professor').all().order_by('-criado_em')
    serializer_class = TemaSerializer

    def get_permissions(self):
        # Apenas professores podem criar, editar ou deletar temas. O resto (listar) exige apenas login.
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsProfessor()]
        return [permissions.IsAuthenticated()]

    def create(self):
        tema = criar_tema(self.request.professor_id, self.request.titulo, self.request.data_entrega)
        return Response(TemaSerializer(tema).data, status=status.HTTP_201_CREATED)


class RedacaoViewSet(viewsets.ModelViewSet):
    # Otimização massiva de JOINs
    queryset = Redacao.objects.select_related('aluno', 'tema', 'assinatura').prefetch_related('avaliacao').all().order_by('-criado_em')
    serializer_class = RedacaoSerializer

    def get_permissions(self):
        # Apenas alunos podem submeter redações
        if self.action == 'create':
            return [IsAluno()]
        return [permissions.IsAuthenticated()]

    def create(self):
        # Por segurança, pegamos o ID do aluno diretamente do usuário logado no token
        aluno_id = self.request.user.id
        tema_id = self.request.get('tema')
        texto_redacao = self.request.get('texto_redacao')
        assinatura_id = self.request.get('assinatura_id')

        try:
            redacao = submeter_redacao(aluno_id, tema_id, texto_redacao, assinatura_id)
            return Response(RedacaoSerializer(redacao).data, status=status.HTTP_201_CREATED)
        except ValueError as e:
            # Captura a exceção de prazo encerrado ou redação vazia levantada no Service
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    # Rota Customizada: /api/redacoes/{id}/revisar_nota/
    @action(detail=True, methods=['post'], permission_classes=[IsProfessor])
    def revisar_nota(self, request, pk=None):
        redacao_id = pk
        professor_id = request.user.id # O ID vem automaticamente de quem está logado
        notas_acuradas = request.data

        try:
            avaliacao = nota_professor(redacao_id, professor_id, notas_acuradas)
            # Como a classe da view é de Redacao, precisamos importar o serializer da Avaliacao aqui
            from .serializers import AvaliacaoSerializer
            return Response(AvaliacaoSerializer(avaliacao).data, status=status.HTTP_200_OK)
        except PermissionError as e:
            # Captura erro caso o professor tente corrigir turma de outro professor
            return Response({'erro': str(e)}, status=status.HTTP_403_FORBIDDEN)

    # Rota Customizada: /api/redacoes/{id}/processar_ia/
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def processar_ia(self, request, pk=None):
        redacao_id = pk
        avaliacao = nota_IA(redacao_id)
        from .serializers import AvaliacaoSerializer
        return Response(AvaliacaoSerializer(avaliacao).data, status=status.HTTP_200_OK)


class AvaliacaoViewSet(viewsets.ReadOnlyModelViewSet):
    # Como as avaliações são criadas pelos Services (IA e Professor), o Frontend só precisa de permissão de leitura aqui.
    permission_classes = [permissions.IsAuthenticated]
    queryset = Avaliacao.objects.select_related('redacao').all()
    serializer_class = AvaliacaoSerializer
