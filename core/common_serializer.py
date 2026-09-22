from rest_framework import serializers

class CommonSerializer(serializers.ModelSerializer):
    criado_em = serializers.DateTimeField(read_only=True)
    atualizado_em = serializers.DateTimeField(read_only=True)

    class Meta:
        fields = ['id', 'criado_em', 'atualizado_em', 'ativo']