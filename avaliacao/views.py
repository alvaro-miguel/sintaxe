from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Tema, Redacao, Avaliacao
from .serializers import TemaSerializer, RedacaoSerializer, AvaliacaoSerializer
from .services import criar_tema, submeter_redacao, nota_IA, nota_professor


class IsProfessor(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.tipo_usuario == 'PROFESSOR')


class IsAluno(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.tipo_usuario == 'ALUNO')

    
class TemaViewSet(viewsets.ModelViewSet):
    queryset = Tema.active_objects.select_related('professor').all().order_by('-criado_em')
    serializer_class = TemaSerializer

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsProfessor()]
        return [permissions.IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        try:
            professor = request.user.id
            titulo = request.data.get('titulo')
            data_entrega = request.data.get('data_entrega')
            tema = criar_tema(professor, titulo, data_entrega)
            return Response(TemaSerializer(tema).data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'erro':str(e)}, status=status.HTTP_400_BAD_REQUEST) 

class RedacaoViewSet(viewsets.ModelViewSet):
    queryset = Redacao.active_objects.select_related('aluno', 'tema', 'assinatura').prefetch_related('avaliacao').all().order_by('-criado_em')
    serializer_class = RedacaoSerializer

    def get_permissions(self):
        if self.action == 'create':
            return [IsAluno()]
        return [permissions.IsAuthenticated()]

    def create(self, request, *args, **kwargs):
        aluno_id = request.user.id
        tema_id = request.data.get('tema')
        texto_redacao = request.data.get('texto_redacao')
        assinatura_id = request.data.get('assinatura_id')

        try:
            redacao = submeter_redacao(aluno_id, tema_id, texto_redacao, assinatura_id)
            return Response(RedacaoSerializer(redacao).data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({'erro': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], permission_classes=[IsProfessor])
    def revisar_nota(self, request, pk=None):
        redacao_id = pk
        professor_id = request.user.id
        notas_acuradas = request.data

        try:
            avaliacao = nota_professor(redacao_id, professor_id, notas_acuradas)
            # Como a classe da view é de Redacao, precisamos importar o serializer da Avaliacao aqui
            return Response(AvaliacaoSerializer(avaliacao).data, status=status.HTTP_200_OK)
        except PermissionError as e:
            # Captura erro caso o professor tente corrigir turma de outro professor
            return Response({'erro': str(e)}, status=status.HTTP_403_FORBIDDEN)

   
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def processar_ia(self, request, pk=None):
        redacao_id = pk
        avaliacao = nota_IA(redacao_id)
        return Response(AvaliacaoSerializer(avaliacao).data, status=status.HTTP_200_OK)


class AvaliacaoViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Avaliacao.active_objects.select_related('redacao').all()
    serializer_class = AvaliacaoSerializer
