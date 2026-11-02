from django.core.exceptions import ObjectDoesNotExist
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from .models import Assinatura, Plano
from .serializers import AssinaturaSerializer, PlanoSerializer
from .services import assinar_plano, cancelar_assinatura, criar_plano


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


class PlanoViewSet(viewsets.ModelViewSet):
    """
    Vitrine de planos.
    Escrita (update/partial_update/destroy) restrita ao professor dono ou staff.
    """

    serializer_class = PlanoSerializer
    queryset = Plano.active_objects.all()

    def get_queryset(self):
        user = self.request.user
        queryset = Plano.active_objects.select_related('professor').order_by('-criado_em')

        if getattr(self, 'action', None) in ('update', 'partial_update', 'destroy') and not user.is_staff:
            return queryset.filter(professor=user)

        return queryset


    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsProfessor()]
        return [permissions.AllowAny()]


    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dados = serializer.validated_data

        try:
            plano = criar_plano(
                professor_id=request.user.id,
                nome_plano=dados['nome_plano'],
                valor=dados['valor'],
                num_redacoes=dados['num_redacoes'],
            )
        except (ValueError, ObjectDoesNotExist) as erro:
            return Response({'erro': str(erro)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(PlanoSerializer(plano).data, status=status.HTTP_201_CREATED)


    def destroy(self, request, *args, **kwargs):
        plano = self.get_object()

        if plano.professor_id != request.user.id and not request.user.is_staff:
            return Response(
                {'erro': 'Você não tem permissão para excluir este plano.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        plano.delete() 
        return Response(status=status.HTTP_204_NO_CONTENT)


class AssinaturaViewSet(viewsets.ModelViewSet):
    """
    Aluno contrata e enxerga apenas as próprias assinaturas.
    Professor enxerga as assinaturas dos seus planos. Staff enxerga todas.
    """

    serializer_class = AssinaturaSerializer
    http_method_names = ['get', 'post', 'delete', 'head', 'options']

    def get_permissions(self):
        if self.action == 'create':
            return [IsAluno()]
        return [permissions.IsAuthenticated()]


    def get_queryset(self):
        user = self.request.user
        queryset = (
            Assinatura.active_objects
            .select_related('plano', 'plano__professor', 'aluno')
            .order_by('-criado_em')
        )

        if user.is_staff:
            return queryset
        if getattr(user, 'tipo_usuario', None) == 'ALUNO':
            return queryset.filter(aluno=user)
        if getattr(user, 'tipo_usuario', None) == 'PROFESSOR':
            return queryset.filter(plano__professor=user)
        return queryset.none()


    def create(self, request, *args, **kwargs):
        plano_id = request.data.get('plano') or request.data.get('plano_id')

        try:
            assinatura = assinar_plano(request.user.id, plano_id)
        except (ValueError, ObjectDoesNotExist) as erro:
            return Response({'erro': str(erro)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            AssinaturaSerializer(assinatura).data,
            status=status.HTTP_201_CREATED,
        )


    def destroy(self, request, *args, **kwargs):
        assinatura = self.get_object()

        if assinatura.aluno_id != request.user.id and not request.user.is_staff:
            return Response(
                {'erro': 'Você não pode cancelar esta assinatura.'},
                status=status.HTTP_403_FORBIDDEN,
            )

        cancelar_assinatura(assinatura.id, assinatura.aluno_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
