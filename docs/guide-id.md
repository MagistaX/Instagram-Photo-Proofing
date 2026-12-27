# Focus Proof 0.3 • Windows 11 x64

Ekstrak ZIP ke folder yang bisa ditulis. Launcher mencari uv di folder umum dan PATH. Jika tidak ditemukan, launcher menjalankan installer PowerShell resmi Astral ke .tools tanpa mengubah PATH permanen. Python dan cache uv dapat berada di lokasi standar pengguna. Klik dua kali Start.cmd. Koneksi internet diperlukan untuk pemasangan Python 3.12 dan pustaka saat pertama dijalankan. Setelah itu aplikasi memproses foto secara lokal di CPU. Tidak ada login atau unggahan otomatis.

## Source vs Spectrum

Di panel Compare pilih Source vs Spectrum. A menampilkan piksel asli setelah orientasi EXIF dan konversi warna ke sRGB. B memakai satu kali kompresi JPEG Spectrum pada ukuran yang sama. Crop, resize, sharpening dan quality ekspor dilewati. Ctrl+S menyimpan B persis seperti keluaran Spectrum, tanpa menyisipkan ICC atau melakukan encoding ulang. Pengaturan ekspor normal tetap tersedia ketika kembali ke Export vs Spectrum. Batas input native 90 MP dan 65.000 piksel per sisi. Foto resolusi tinggi membutuhkan lebih banyak RAM dan waktu pemrosesan.

## Export vs Spectrum • mode awal

A menampilkan JPEG sRGB yang akan disimpan oleh Ctrl+S. B menunjukkan hasil encoding ulang A oleh bagian JPEG Spectrum yang dikompilasi dengan MozJPEG. Tidak ada koneksi ke server Meta. Untuk memeriksa hasil Instagram sesungguhnya gunakan Source vs IG copy. Saat IG copy dipakai, mode berubah ke Export vs IG copy dan dapat dikembalikan melalui Compare.

- Android defaults mengikuti pengaturan JPEG publik Spectrum dengan trellis, progressive dan compatible DC. Scan optimization dan tabel PSNR nonaktif.
- iOS settings mengikuti flag iOS di Configuration.h dengan trellis aktif, progressive dan compatible DC nonaktif. Menggunakan versi MozJPEG yang sama dengan profil Android.
- Android + scan optimization mengaktifkan optimasi scan sebagai eksperimen.
- Quality 75 berasal dari QualityDefault di LibJpegCompressor.h. Rentang 10–95. Angka ini bukan hasil pengukuran Instagram. 4:4:4 mengikuti ekspor. Coba 4:2:0 untuk mengecek detail berwarna.
- Bandingkan pada zoom 100%. Periksa garis rambut, warna di tepi kostum dan bulu mata. Angka KB B adalah ukuran aliran JPEG tanpa profil ICC tambahan. B memakai piksel sRGB dari A.
- Jika DLL tidak bisa dimuat, aplikasi menampilkan error. Pastikan folder native ada di samping app.py. Tidak ada penggantian encoder otomatis.

## Menyiapkan foto

1. Buka hasil edit SDR via Open atau Ctrl+O. Gunakan JPEG, PNG, WebP atau TIFF RGB 8-bit. Untuk ARW atau DNG, ekspor dulu dari Lightroom atau ACR. Profil ICC yang kompatibel dikonversi ke sRGB. File tanpa profil dianggap sRGB. Transparansi diratakan ke putih. Hindari input HDR dan 16-bit.
2. Pilih 3:4 (1080 × 1440), 4:5 (1080 × 1350), persegi atau lanskap. Crop position menggeser area yang dipotong pada sumbu yang memiliki ruang berlebih. Original / Fit mempertahankan seluruh foto dalam batas 1080 × 1440 tanpa crop, padding atau pembesaran. Foto 4000 × 6000 menjadi 960 × 1440. Ruang abu-abu di luar foto hanya bagian dari area kerja. Instagram mungkin memotong rasio ekstrem.
3. Mulai dari Lanczos 3 dan Portrait. Gunakan Resized vs export untuk melihat efek sharpening serta encoding. Jika terlihat garis terang di tepi wig, turunkan Fine detail, naikkan Halo protection, atau coba Bicubic. Detail memperkuat tekstur. Off menonaktifkan sharpening.
4. Gunakan 100% untuk memeriksa piksel. Gulir untuk zoom, seret area foto untuk pan, klik dua kali untuk beralih Fit dan 100%. Seret pembatas putih. A berada di kiri atau atas. B berada di kanan atau bawah.
5. Di mode ekspor biasa, Ctrl+S menyimpan JPEG sRGB 4:4:4 sesuai preview Export, tanpa EXIF asli. Simulasi tidak disimpan ke hasil. Nama input dilindungi.

## Memeriksa hasil Instagram

- Export vs JPEG simulation mengompres ulang hasil ekspor dengan JPEG 4:2:0. Nilai 80 hanya contoh. Bandingkan 70, 80 dan 90 untuk menguji ketahanan detail.
- Untuk uji aktual, unggah hasil ekspor ke akunmu tanpa edit lanjutan. Buka postingan foto tunggal milikmu di browser desktop. Di DevTools pilih Network dan filter Img, muat ulang halaman, periksa Preview untuk menemukan respons gambar yang tepat. Buka respons gambar di tab baru dan simpan file langsung jika tersedia. Gunakan versi dengan dimensi yang sama. Screenshot, thumbnail, file yang dikirim melalui chat atau di-save ulang lewat editor bisa memberi hasil berbeda.
- Buka JPEG yang benar-benar diunggah sebagai Open. Klik IG copy dan pilih file dari browser. Pilih Source vs IG copy untuk membandingkan input tanpa filter dan tanpa encoding ulang. Mode ini menonaktifkan ekspor. Jika ukuran berbeda, B disesuaikan dengan bidang A dan perbandingan tidak lagi identik per piksel. Tidak ada penyelarasan otomatis untuk crop berbeda.
- Export vs IG copy membandingkan usulan ekspor baru dengan salinan tetap. Mengubah slider hanya memengaruhi A. Muat ulang salinan yang sesuai jika mengganti foto sumber.
- Export vs matched JPEG memakai tabel kuantisasi dan subsampling dari salinan JPEG RGB kompatibel. Mode ini bisa dipakai untuk foto lain. Ini perkiraan lokal dengan encoder Pillow. Proses resize server, penyesuaian perangkat, jenis encoder dan optimasi internal Instagram tidak diketahui. Salinan dari browser hanya mewakili versi yang diterima browser tersebut. WebP dan PNG bisa dibandingkan langsung tetapi tidak menyediakan tabel JPEG.

## Teknis

Sharpening dua skala pada luma memakai Gaussian 0,75 dan 2 piksel. Gain ditekan pada area rata dan dibatasi menurut nilai min/max lokal. Preset adalah titik awal visual. Batas input 90 MP. Pemrosesan preview berjalan di worker setelah slider berhenti. Pembacaan file dan konversi warna awal berjalan di thread UI. Untuk tes lokal jalankan `.venv\Scripts\python.exe -m tests.test_app` setelah pemasangan.
