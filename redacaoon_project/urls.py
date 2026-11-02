from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from avaliacao.views import AvaliacaoViewSet, RedacaoViewSet, TemaViewSet
from core.views import UsuarioViewSet
from marketplace.views import AssinaturaViewSet, PlanoViewSet

router = DefaultRouter()
router.register(r'usuarios', UsuarioViewSet, basename='usuario')
router.register(r'planos', PlanoViewSet, basename='plano')
router.register(r'assinaturas', AssinaturaViewSet, basename='assinatura')
router.register(r'temas', TemaViewSet, basename='tema')
router.register(r'redacoes', RedacaoViewSet, basename='redacao')
router.register(r'avaliacoes', AvaliacaoViewSet, basename='avaliacao')

urlpatterns = [
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/', include(router.urls)),
]
