from django.core.exceptions import ObjectDoesNotExist
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Avaliacao, Redacao, Tema
from .serializers import (
    AvaliacaoCorrecaoSerializer,
    AvaliacaoSerializer,
    RedacaoSerializer,
    TemaSerializer,
)
from .services import criar_tema, nota_IA, nota_professor, submeter_redacao


class IsProfessor(permissions.BasePermission):
    message = 'Apenas professores podem executar esta ação.'

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, 'tipo_usuario', None) == 'PROFESSOR'
        )


class IsAluno(permissions.BasePermission):
    message = 'Apenas alunos podem executar esta ação.'

    def has_permission(self, request, view):
        user = request.user
        return bool(
            user
            and user.is_authenticated
            and getattr(user, 'tipo_usuario', None) == 'ALUNO'
        )


class TemaViewSet(viewsets.ModelViewSet):
    """
    Professor cria/gerencia os próprios temas.
    Aluno consulta todos os temas ativos.
    """

    serializer_class = TemaSerializer

    def get_queryset(self):
        user = self.request.user
        queryset = Tema.active_objects.select_related('professor').order_by('-criado_em')

        if user.is_staff:
            return queryset
        if getattr(user, 'tipo_usuario', None) == 'PROFESSOR':
            return queryset.filter(professor=user)
        return queryset


    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsProfessor()]
        return [permissions.IsAuthenticated()]


    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            tema = criar_tema(
                professor_id=request.user.id,
                titulo_tema=serializer.validated_data['titulo'],
                data_entrega=serializer.validated_data.get('data_entrega'),
            )
        except ValueError as erro:
            return Response({'erro': str(erro)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(TemaSerializer(tema).data, status=status.HTTP_201_CREATED)


class RedacaoViewSet(viewsets.ModelViewSet):
    """
    Aluno: cria e vê as próprias redações
    Professor: vê as redações do seu plano
    Conteúdo/status: mudam pelos services
    """

    serializer_class = RedacaoSerializer
    http_method_names = ['get', 'post', 'delete', 'head', 'options']


    def get_queryset(self):
        user = self.request.user
        queryset = (
            Redacao.active_objects
            .select_related('aluno', 'tema', 'assinatura__plano__professor', 'avaliacao')
            .order_by('-criado_em')
        )

        if user.is_staff:
            return queryset
        if getattr(user, 'tipo_usuario', None) == 'ALUNO':
            return queryset.filter(aluno=user)
        if getattr(user, 'tipo_usuario', None) == 'PROFESSOR':
            return queryset.filter(assinatura__plano__professor=user)
        return queryset.none()


    def get_permissions(self):
        if self.action == 'create':
            return [IsAluno()]
        return [permissions.IsAuthenticated()]


    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dados = serializer.validated_data

        try:
            redacao = submeter_redacao(
                aluno_id=request.user.id,
                tema_id=dados['tema'].id,
                texto_redacao=dados['texto_redacao'],
                assinatura_id=dados['assinatura'].id,
            )
        except ObjectDoesNotExist:
            return Response(
                {'erro': 'Aluno, tema ou assinatura não encontrado.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        except ValueError as erro:
            return Response({'erro': str(erro)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(RedacaoSerializer(redacao).data, status=status.HTTP_201_CREATED)


    def destroy(self, request, *args, **kwargs):
        redacao = self.get_object()

        if not (request.user.is_staff or redacao.aluno_id == request.user.id):
            return Response(
                {'erro': str(e)},
                status=status.HTTP_403_FORBIDDEN,
            )

        redacao.delete()  
        return Response(status=status.HTTP_204_NO_CONTENT)


    @action(detail=True, methods=['post'], permission_classes=[IsProfessor])
    def revisar_nota(self, request, pk=None):
        redacao = self.get_object()

        serializer = AvaliacaoCorrecaoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            avaliacao = nota_professor(
                redacao_id=redacao.id,
                professor_id=request.user.id,
                notas_acuradas=serializer.validated_data,
            )
        except PermissionError as erro:
            return Response({'erro': str(erro)}, status=status.HTTP_403_FORBIDDEN)
        except ObjectDoesNotExist:
            return Response(
                {'erro': 'Avaliação prévia da IA não encontrada para esta redação.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        except ValueError as erro:
            return Response({'erro': str(erro)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(AvaliacaoSerializer(avaliacao).data, status=status.HTTP_200_OK)


    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def processar_ia(self, request, pk=None):
        redacao = self.get_object()

        try:
            avaliacao = nota_IA(redacao.id)
        except ObjectDoesNotExist:
            return Response(
                {'erro': 'Redação não encontrada.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        if avaliacao is None:
            return Response(
                {'erro': 'Correção por IA indisponível no momento.'},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        return Response(AvaliacaoSerializer(avaliacao).data, status=status.HTTP_202_ACCEPTED)


class AvaliacaoViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Avaliações: services (IA e professor)
    API: somente leitura, filtrada por perfil
    """

    serializer_class = AvaliacaoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = Avaliacao.active_objects.select_related(
            'redacao',
            'redacao__aluno',
            'redacao__tema',
            'redacao__assinatura__plano__professor',
            'professor',
        ).order_by('-criado_em')

        if user.is_staff:
            return queryset
        if getattr(user, 'tipo_usuario', None) == 'ALUNO':
            return queryset.filter(redacao__aluno=user)
        if getattr(user, 'tipo_usuario', None) == 'PROFESSOR':
            return queryset.filter(redacao__assinatura__plano__professor=user)
        return queryset.none()
