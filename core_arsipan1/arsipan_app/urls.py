from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import ScanUploadAPIView

urlpatterns = [
    # URL untuk otentikasi
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),

    # URL baru untuk API scan
    path('api/scan-upload/', ScanUploadAPIView.as_view(), name='scan_upload'),

    # URL Halaman Utama & Dokumen
    path('', views.home, name='home'),
    path('arsip/', views.arsip, name='arsip'),
    path('unggah/', views.unggah, name='unggah'),
    path('kontak/', views.kontak, name='kontak'),
    path('dokumen/<int:pk>/', views.dokumen_detail, name='dokumen_detail'),
    path('dokumen/<int:pk>/edit/', views.dokumen_edit, name='dokumen_edit'),
    path('dokumen/<int:pk>/hapus/', views.dokumen_hapus, name='dokumen_hapus'),
    path('dokumen/<int:pk>/preview/', views.dokumen_preview, name='dokumen_preview'),

    # URL untuk Manajemen
    path('manajemen/', views.manajemen, name='manajemen'),
    path('manajemen/pengguna/', views.manajemen_pengguna, name='manajemen_pengguna'),
    path('manajemen/kategori/', views.manajemen_kategori, name='manajemen_kategori'),
    path('manajemen/pengguna/tambah/', views.manajemen_tambah_pengguna, name='manajemen_tambah_pengguna'),
    path('manajemen/kategori/tambah/', views.manajemen_tambah_kategori, name='manajemen_tambah_kategori'),
    path('manajemen/pengguna/<int:pk>/edit/', views.manajemen_edit_pengguna, name='manajemen_edit_pengguna'),
    path('manajemen/pengguna/<int:pk>/hapus/', views.manajemen_hapus_pengguna, name='manajemen_hapus_pengguna'),
    path('manajemen/kategori/<int:pk>/edit/', views.manajemen_edit_kategori, name='manajemen_edit_kategori'),
    path('manajemen/kategori/<int:pk>/hapus/', views.manajemen_hapus_kategori, name='manajemen_hapus_kategori'),
]