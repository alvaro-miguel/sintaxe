from django.contrib import admin
from .models import Tema, Redacao, Avaliacao

@admin.register(Tema)
class TemaAdmin(admin.ModelAdmin):
    list_display = ('tema', 'turma', 'dataPublicacao', 'dataFimEntrega')
    search_fields = ('tema', 'turma__codigoTurma')
    list_filter = ('turma__escola', 'dataPublicacao', 'dataFimEntrega')

@admin.register(Redacao)
class RedacaoAdmin(admin.ModelAdmin):
    list_display = ('aluno', 'tema', 'status', 'dataEnvio')
    search_fields = ('aluno__username', 'tema__tema')
    list_filter = ('status', 'dataEnvio', 'tema__turma')

@admin.register(Avaliacao)
class AvaliacaoAdmin(admin.ModelAdmin):
    list_display = ('redacao', 'notaFinal')
    search_fields = ('redacao__aluno__username', 'redacao__tema__tema')
    list_filter = ('notaFinal',)
