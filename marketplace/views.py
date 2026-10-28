from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Plano, Assinatura
from .serializers import PlanoSerializer, AssinaturaSerializer
from .services import criar_plano, assinar_plano, cancelar_assinatura


class IsProfessor(permissions.BasePermission):
    """Permite acesso apenas a usuários do tipo PROFESSOR."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.tipo_usuario == 'PROFESSOR')


class IsAluno(permissions.BasePermission):
    """Permite acesso apenas a usuários do tipo ALUNO."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.tipo_usuario == 'ALUNO')


class PlanoViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar a vitrine de Planos.
    - Qualquer usuário (inclusive não autenticado) pode listar e consultar planos.
    - Apenas Professores podem cadastrar, alterar ou excluir planos.
    """
    queryset = Plano.active_objects.select_related('professor').all().order_by('-criado_em')
    serializer_class = PlanoSerializer

    def get_permissions(self):
        # Apenas professores podem criar, editar ou desativar planos
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsProfessor()]
        # Leitura da vitrine é livre
        return [permissions.AllowAny()]

    def create(self, request, *args, **kwargs):
        # Por segurança, o professor é sempre o usuário logado via token
        professor_id = request.user.id
        nome_plano = request.data.get('nome_plano')
        valor = request.data.get('valor')
        num_redacoes = request.data.get('num_redacoes')

        try:
            plano = criar_plano(professor_id, nome_plano, valor, num_redacoes)
            return Response(PlanoSerializer(plano).data, status=status.HTTP_201_CREATED)
        except ValueError as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        plano = self.get_object()
        plano.delete()  # Executa o soft-delete do CommonModel
        return Response(status=status.HTTP_204_NO_CONTENT)


class AssinaturaViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gerenciar a contratação de planos e carteira de créditos dos alunos.
    - Apenas Alunos têm acesso a este endpoint.
    - Cada aluno só enxerga as suas próprias assinaturas ativas.
    """
    serializer_class = AssinaturaSerializer
    permission_classes = [permissions.IsAuthenticated, IsAluno]

    def get_queryset(self):
        # Isolamento de dados: aluno só visualiza as assinaturas dele mesmo
        user = self.request.user
        if user.is_staff:
            return Assinatura.active_objects.select_related('plano', 'aluno').all().order_by('-criado_em')
        return Assinatura.active_objects.filter(aluno=user).select_related('plano', 'aluno').order_by('-criado_em')

    def create(self, request, *args, **kwargs):
        # O ID do aluno vem diretamente do token de autenticação
        aluno_id = request.user.id
        plano_id = request.data.get('plano') or request.data.get('plano_id')

        try:
            assinatura = assinar_plano(aluno_id, plano_id)
            return Response(AssinaturaSerializer(assinatura).data, status=status.HTTP_201_CREATED)
        except ValueError as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        assinatura = self.get_object()
        cancelar_assinatura(assinatura.id, request.user.id)
        return Response(status=status.HTTP_204_NO_CONTENT)

    # Rota Customizada: /api/assinaturas/{id}/cancelar/
    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        try:
            cancelar_assinatura(pk, request.user.id)
            return Response({'mensagem': 'Assinatura cancelada com sucesso.'}, status=status.HTTP_200_OK)
        except ValueError as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)
