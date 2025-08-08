# arsipan_app/models.py

from django.db import models
from django.contrib.auth.models import User

# Model untuk Kategori Dokumen
class Kategori(models.Model):
    nama = models.CharField(max_length=100, unique=True)
    
    def __str__(self):
        return self.nama
    
    class Meta:
        verbose_name_plural = "Kategori"

# Model untuk Dokumen yang Diarsip
class Dokumen(models.Model):
    nama = models.CharField(max_length=255)
    
    kategori = models.ForeignKey(Kategori, on_delete=models.SET_NULL, null=True, blank=True)
    
    file = models.FileField(upload_to='dokumen/')
    
    deskripsi = models.TextField(null=True, blank=True)
    
    # --- Field yang ditambahkan ---
    tanggal_diajukan = models.DateField(null=True, blank=True)
    
    tanggal_unggah = models.DateTimeField(auto_now_add=True)
    
    diunggah_oleh = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.nama
    
    class Meta:
        verbose_name_plural = "Dokumen"