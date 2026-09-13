from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Endereco, Escola, Turma

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('Informações Adicionais', {'fields': ('tipoUsuario', 'matricula', 'telefone')}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'tipoUsuario', 'is_staff')
    list_filter = ('tipoUsuario', 'is_staff', 'is_superuser', 'is_active', 'groups')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'matricula')

@admin.register(Endereco)
class EnderecoAdmin(admin.ModelAdmin):
    list_display = ('rua', 'numeroCasa', 'bairro', 'cidade', 'estado', 'cep')
    search_fields = ('rua', 'bairro', 'cidade', 'cep')
    list_filter = ('estado', 'cidade')

@admin.register(Escola)
class EscolaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'cnpj', 'telefone', 'email')
    search_fields = ('nome', 'cnpj', 'email')
    filter_horizontal = ('membros',)

@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    list_display = ('codigoTurma', 'escola', 'professor')
    search_fields = ('codigoTurma', 'escola__nome', 'professor__username')
    list_filter = ('escola',)
    filter_horizontal = ('alunos',)
