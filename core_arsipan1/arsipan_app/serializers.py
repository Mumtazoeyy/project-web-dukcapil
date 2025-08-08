from rest_framework import serializers
from .models import Dokumen

class DokumenSerializer(serializers.ModelSerializer):
    class Meta:
        model = Dokumen
        fields = ['id', 'nama', 'kategori', 'file', 'deskripsi', 'diunggah_oleh', 'tanggal_diajukan']