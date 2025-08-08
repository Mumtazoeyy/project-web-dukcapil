# arsipan_app/admin.py

from django.contrib import admin
from django.utils.translation import ngettext
from .models import Kategori, Dokumen

# Konfigurasi Admin untuk Model Kategori
@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ('nama',)
    search_fields = ('nama',)

# Konfigurasi Admin untuk Model Dokumen
@admin.register(Dokumen)
class DokumenAdmin(admin.ModelAdmin):
    list_display = ('nama', 'kategori', 'tanggal_unggah', 'diunggah_oleh')
    list_filter = ('kategori', 'tanggal_unggah', 'diunggah_oleh')
    search_fields = ('nama', 'deskripsi')
    date_hierarchy = 'tanggal_unggah'
    ordering = ('-tanggal_unggah',)

    # Menambahkan action untuk menghapus dokumen yang dipilih
    actions = ['hapus_dokumen_terpilih']

    @admin.action(description='Hapus dokumen yang terpilih')
    def hapus_dokumen_terpilih(self, request, queryset):
        deleted_count = queryset.count()
        queryset.delete()
        self.message_user(
            request,
            ngettext(
                '%d dokumen berhasil dihapus.',
                '%d dokumen berhasil dihapus.',
                deleted_count,
            ) % deleted_count,
            level='success'
        )

    # Menambahkan field diunggah_oleh agar terisi otomatis
    def save_model(self, request, obj, form, change):
        if not obj.diunggah_oleh_id:
            obj.diunggah_oleh = request.user
        super().save_model(request, obj, form, change)