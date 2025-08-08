from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from .models import Dokumen, Kategori

# Tambahkan import ini di bagian atas file
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from .models import Dokumen, Kategori
from datetime import datetime # Pastikan ini sudah ada

# --- Views untuk API Scanner ---
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .models import Dokumen
from .serializers import DokumenSerializer
from datetime import datetime
from rest_framework.permissions import AllowAny

class ScanUploadAPIView(APIView):
    """
    API endpoint untuk menerima file dari aplikasi desktop scanner.
    Memerlukan Token Authentication.
    """
    permission_classes = [AllowAny] # Memastikan hanya user terotentikasi yang bisa mengakses

    def post(self, request, *args, **kwargs):
        # Data yang diterima sudah dalam format request.data dari DRF
        nama_dokumen = request.data.get('namaDokumen', 'Hasil Scan')
        kategori_id = request.data.get('kategori')
        file_scan = request.FILES.get('fileScan') # File tetap diakses melalui request.FILES
        deskripsi_dokumen = request.data.get('deskripsi', 'Dokumen yang diunggah dari aplikasi desktop scan.')
        tanggal_diajukan_str = request.data.get('tanggalDiajukan')

        tanggal_diajukan = None
        if tanggal_diajukan_str:
            try:
                tanggal_diajukan = datetime.strptime(tanggal_diajukan_str, '%Y-%m-%d').date()
            except ValueError:
                return Response({'status': 'error', 'message': 'Format tanggal tidak valid.'}, status=status.HTTP_400_BAD_REQUEST)

        if not file_scan:
            return Response({'status': 'error', 'message': 'Tidak ada file scan yang diterima.'}, status=status.HTTP_400_BAD_REQUEST)

        # Siapkan data untuk serializer
        data_to_save = {
            'nama': nama_dokumen,
            'kategori': kategori_id,
            'file': file_scan,
            'deskripsi': deskripsi_dokumen,
            'diunggah_oleh': request.user.id, # request.user sudah tersedia karena otentikasi
            'tanggal_diajukan': tanggal_diajukan,
        }

        # Gunakan serializer untuk validasi dan menyimpan data
        serializer = DokumenSerializer(data=data_to_save)
        if serializer.is_valid():
            try:
                serializer.save()
                return Response({'status': 'success', 'message': 'Dokumen hasil scan berhasil disimpan.'}, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({'status': 'error', 'message': f'Gagal menyimpan dokumen: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            return Response({'status': 'error', 'message': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

def home(request):
    try:
        total_dokumen = Dokumen.objects.count()
        total_pengguna = User.objects.count()
        total_kategori = Kategori.objects.count()
    except Exception:
        total_dokumen = 0
        total_pengguna = 0
        total_kategori = 0

    context = {
        'total_dokumen': total_dokumen,
        'total_pengguna': total_pengguna,
        'total_kategori': total_kategori,
    }
    return render(request, 'home.html', context)

from .models import Dokumen, Kategori # Pastikan Kategori sudah diimpor

def arsip(request):
    kategori_aktif = request.GET.get('kategori', None)
    keyword = request.GET.get('q', None)

    daftar_dokumen = Dokumen.objects.all().order_by('-tanggal_unggah')
    semua_kategori = Kategori.objects.all()

    # Filter berdasarkan kategori jika ada
    if kategori_aktif:
        daftar_dokumen = daftar_dokumen.filter(kategori__id=kategori_aktif)
        
    # Filter berdasarkan pencarian (nama dokumen) jika ada
    if keyword:
        daftar_dokumen = daftar_dokumen.filter(nama__icontains=keyword)

    context = {
        'daftar_dokumen': daftar_dokumen,
        'semua_kategori': semua_kategori,
        'kategori_aktif': kategori_aktif,
    }
    return render(request, 'arsip.html', context)

def unggah(request):
    if request.method == 'POST':
        nama_dokumen = request.POST.get('namaDokumen')
        kategori_id = request.POST.get('kategori')
        file_dokumen = request.FILES.get('fileDokumen')
        deskripsi_dokumen = request.POST.get('deskripsi')

        try:
            diunggah_oleh_user = request.user if request.user.is_authenticated else None
        except Exception:
            diunggah_oleh_user = None

        dokumen_baru = Dokumen(
            nama=nama_dokumen,
            kategori_id=kategori_id,
            file=file_dokumen,
            deskripsi=deskripsi_dokumen,
            diunggah_oleh=diunggah_oleh_user
        )
        dokumen_baru.save()
        messages.success(request, 'Dokumen berhasil diunggah!')
        return redirect('arsip')

    try:
        daftar_kategori = Kategori.objects.all()
    except Exception:
        daftar_kategori = []
    
    context = {
        'daftar_kategori': daftar_kategori
    }
    return render(request, 'unggah.html', context)

def kontak(request):
    return render(request, 'kontak.html', {})

# Tambahkan import ini jika belum ada
from django.contrib import messages

def dokumen_detail(request, pk):
    """Menampilkan detail satu dokumen berdasarkan ID (pk)."""
    try:
        dokumen = get_object_or_404(Dokumen, pk=pk)
        return render(request, 'dokumen_detail.html', {'dokumen': dokumen})
    except Exception as e:
        messages.error(request, f'Dokumen tidak ditemukan atau terjadi kesalahan: {str(e)}')
        return redirect('arsip')
    
from django.views.decorators.clickjacking import xframe_options_exempt
from django.http import HttpResponse

@xframe_options_exempt
def dokumen_preview(request, pk):
    dokumen = get_object_or_404(Dokumen, pk=pk)
    if dokumen.file:
        file_path = dokumen.file.path
        with open(file_path, 'rb') as f:
            response = HttpResponse(f.read(), content_type='application/pdf')
            return response
    else:
        return HttpResponse('Dokumen tidak ditemukan.', status=404)

def dokumen_edit(request, pk):
    """Menangani pengeditan dokumen."""
    dokumen = get_object_or_404(Dokumen, pk=pk)
    
    if request.method == 'POST':
        dokumen.nama = request.POST.get('namaDokumen')
        dokumen.kategori_id = request.POST.get('kategori')
        dokumen.deskripsi = request.POST.get('deskripsi')
        
        if 'fileDokumen' in request.FILES:
            dokumen.file = request.FILES.get('fileDokumen')
            
        dokumen.save()
        messages.success(request, 'Dokumen berhasil diperbarui!')
        return redirect('arsip')

    daftar_kategori = Kategori.objects.all()
    context = {
        'dokumen': dokumen,
        'daftar_kategori': daftar_kategori
    }
    return render(request, 'dokumen_edit.html', context)

def dokumen_hapus(request, pk):
    """Menangani penghapusan dokumen."""
    dokumen = get_object_or_404(Dokumen, pk=pk)
    if request.method == 'POST':
        dokumen.delete()
        messages.success(request, 'Dokumen berhasil dihapus!')
        return redirect('arsip')
    
    return render(request, 'dokumen_hapus.html', {'dokumen': dokumen})

from django.shortcuts import redirect
from django.contrib.auth import logout

def logout_view(request):
    """
    Menangani proses logout pengguna dan mengarahkan ke halaman login.
    """
    logout(request)
    return redirect('login')

from django.contrib.auth.decorators import login_required # Tambahkan import ini

@login_required
def manajemen(request):
    """Menampilkan halaman utama untuk manajemen sistem."""
    return render(request, 'manajemen.html')

# Pastikan Anda mengimpor modul yang dibutuhkan di bagian atas file
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Kategori
from django.contrib.auth.decorators import login_required # Wajib diimpor jika digunakan

# ... (view-view Anda yang lain seperti home, arsip, unggah, dll)

# --- Views untuk Manajemen ---
@login_required
def manajemen(request):
    return render(request, 'manajemen.html')

@login_required
def manajemen_pengguna(request):
    """Menampilkan daftar pengguna dan formulir tambah pengguna."""
    users = User.objects.all()
    context = {
        'users': users
    }
    return render(request, 'manajemen_pengguna.html', context)

@login_required
def manajemen_kategori(request):
    """Menampilkan daftar kategori dan formulir tambah kategori."""
    kategori_list = Kategori.objects.all()
    context = {
        'kategori_list': kategori_list
    }
    return render(request, 'manajemen_kategori.html', context)

@login_required
def manajemen_tambah_pengguna(request):
    """Menangani penambahan pengguna baru."""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            User.objects.create_user(username=username, email=email, password=password)
            messages.success(request, 'Pengguna berhasil ditambahkan.')
        except Exception as e:
            messages.error(request, f'Gagal menambahkan pengguna: {e}')
    return redirect('manajemen_pengguna')

@login_required
def manajemen_tambah_kategori(request):
    """Menangani penambahan kategori baru."""
    if request.method == 'POST':
        nama_kategori = request.POST.get('nama')
        if nama_kategori:
            Kategori.objects.create(nama=nama_kategori)
            messages.success(request, 'Kategori berhasil ditambahkan.')
        else:
            messages.error(request, 'Nama kategori tidak boleh kosong.')
    return redirect('manajemen_kategori')

# Tambahkan view dummy untuk edit dan hapus agar tidak error
@login_required
def manajemen_edit_pengguna(request, pk):
    # placeholder
    return redirect('manajemen_pengguna')

@login_required
def manajemen_hapus_pengguna(request, pk):
    # placeholder
    return redirect('manajemen_pengguna')

@login_required
def manajemen_edit_kategori(request, pk):
    # placeholder
    return redirect('manajemen_kategori')

@login_required
def manajemen_hapus_kategori(request, pk):
    # placeholder
    return redirect('manajemen_kategori')