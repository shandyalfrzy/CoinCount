# CoinCount — Penghitung Koin Rupiah

Aplikasi web berbasis AI untuk mendeteksi dan menghitung jumlah serta total nilai koin Rupiah langsung dari foto atau kamera. Cukup unggah gambar koin dari atas, dan rincian pecahan beserta total nominal akan tampil otomatis.

## Pecahan yang Didukung

- **Rp100** (aluminium perak)
- **Rp200** (aluminium ringan)
- **Rp500** (kuningan & Bunga Melati perak)
- **Rp1.000** (baja lapis nikel)

## Fitur Utama

- **Unggah Foto atau Kamera Langsung** — Mendukung `JPG`, `JPEG`, `PNG`, dan `WEBP`, serta jepret langsung dari perangkat.
- **Deteksi & Klasifikasi 2-Tahap** — Memisahkan lokasi koin (`best_det.pt`, YOLO11n) dari pengenalan nominal (`best_cls.pt`, YOLO11s-cls dengan opsi koreksi cahaya, masking, & TTA).
- **Hasil Langsung & Mudah Dibaca** — Menampilkan foto berlabel lingkaran warna, jumlah keping per pecahan, total koin, dan total nilai Rupiah.
- **Antarmuka Ramah Pengguna & Mobile-First** — Tampilan bersih bertema hijau hutan dengan tombol besar ramah sentuh; opsi teknis tetap tersembunyi rapi di menu *Pengaturan lanjutan (opsional)*.

## Cara Menggunakan

1. Buka aplikasi CoinCount (atau jalankan secara lokal).
2. Pilih tab **Unggah Foto** atau **Gunakan Kamera**.
3. Ambil atau pilih foto koin, hasil deteksi dan total uang akan dihitung otomatis.
4. Klik **Hitung Koin** untuk memproses ulang, atau **Ganti Foto** untuk memulai dari foto baru.

### Tips Agar Hasil Lebih Akurat

- Foto lurus dari atas (hindari sudut miring).
- Pastikan cahaya merata dan tidak terlalu silau atau terlalu gelap.
- Pisahkan setiap keping koin agar tidak saling bertumpuk.
- Gunakan latar belakang polos atau kontras dengan warna koin.

## Catatan Akurasi

Model masih dapat keliru pada beberapa kondisi sulit, seperti pantulan cahaya kuat, koin `Rp1.000` yang sangat gelap, atau variasi koin lama (misalnya `Rp100` Kakaktua Raja).

## Menjalankan Secara Lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

Pastikan file model `best_det.pt` dan `best_cls.pt` berada di folder yang sama dengan `app.py`.

## Deploy di Streamlit Community Cloud

Pastikan file/folder berikut ikut di-push ke repositori GitHub:

- `app.py`
- `detector.py`
- `ui_components.py`
- `styles.css`
- `.streamlit/config.toml`
- `assets/`
- `best_cls.pt` dan `best_det.pt`
- `requirements.txt` dan `packages.txt`

> Folder `dataset/`, `foto_uji/`, `eval_out/`, dan `__pycache__/` tidak diperlukan saat deploy.

## Struktur Proyek

```text
CoinCount/
├── .streamlit/config.toml   # Tema terang & warna utama aplikasi
├── assets/                  # Aset gambar koin Rupiah asli & hero
├── app.py                   # Entry point UI Streamlit
├── detector.py              # Pipeline deteksi & klasifikasi 2-tahap
├── ui_components.py         # Komponen HTML/SVG halaman landing
├── styles.css               # Styling responsif mobile-first
├── best_det.pt              # Model detektor lokasi koin (YOLO11n)
├── best_cls.pt              # Model klasifikasi nominal (YOLO11s-cls)
├── eval_pipeline.py         # Utilitas CLI evaluasi model
├── finetune_cls.py          # Skrip fine-tune best_cls.pt
├── requirements.txt
└── packages.txt
```
