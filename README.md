# EAS FOL — Sistem Inferensi Kebijakan

Aplikasi ini menggabungkan **SWI-Prolog, PySwip, Python, dan Streamlit** untuk menguji Knowledge Base (KB) mengenai kasus kucing terjebak di plafon.

Identitas Kelompok:
- 251524104 - Irham Fathifaza
- 251524105 - Ivanka Bunga Aulia
- 251524123 - Syadida Tsaqifa Nada
- 251524124 - Zahra Azkiya Rahmani

## 1. Struktur folder

```text
TUBES-EAS-MATDIS-104_105_123_12/
├── prolog_kb.pl
├── kucing_terjebak.py
├── requirements.txt
└── README.md
```

- `prolog_kb.pl`: menyimpan Facts, Rules, serta fakta untuk tiga skenario.
- `kucing_terjebak.py`: aplikasi Streamlit yang memuat KB, menyediakan delapan pengujian inferensi, dan menerima query kustom.
- `requirements.txt`: daftar library Python yang dibutuhkan.
- `README.md`: petunjuk instalasi dan penggunaan.

## 2. Prasyarat

Pastikan perangkat sudah memiliki:

1. Python 3.10. atau terbaru
2. SWI-Prolog dan perintah `swipl` sudah dapat dijalankan dari PowerShell.
3. pip untuk menginstal library Python.

Jika `swipl --version` tidak dikenali, pastikan folder `bin` instalasi SWI-Prolog sudah ditambahkan ke PATH Windows, kemudian buka ulang terminal.

## 3. Instalasi library

Jalankan:

```powershell
py -m pip install -r requirements.txt
```

Perintah tersebut memasang PySwip dan Streamlit pada Python 3.10. Periksa instalasi jika diperlukan:

## 4. Menjalankan aplikasi

Pastikan `prolog_kb.pl` dan `kucing_terjebak.py` berada dalam folder yang sama. Jalankan:

```powershell
py -m streamlit run kucing_terjebak.py
```

Streamlit akan menjalankan server lokal dan biasanya membuka browser secara otomatis. Jika browser tidak terbuka, salin alamat lokal yang tampil di terminal (umumnya `http://localhost:8501`) ke browser.

Biarkan terminal tetap berjalan selama aplikasi digunakan. Untuk menghentikan aplikasi, tekan `Ctrl + C` pada terminal.

## 5. Urutan penggunaan aplikasi

1. Pastikan status Knowledge Base menunjukkan berhasil dimuat.
2. Pilih salah satu skenario: World 1, World 2, atau World 3.
3. Buka bagian **Pengujian 8 Query Inferensi**.
4. Jalankan setiap query menggunakan tombol **UJI INFERENSI**.
5. Perhatikan status `VALID` atau `TIDAK VALID / TIDAK TERBUKTI`, serta binding variabel yang ditampilkan.
6. Pada bagian **Uji Query Kustom**, masukkan query Prolog menggunakan predikat yang tersedia di KB. Contoh:

```prolog
terjebak(Kucing, Plafon)
```

7. Baca bagian rekomendasi kebijakan dan keterbatasan model.

Rantai inferensi utama yang diuji adalah:

```text
dapat_masuk → terjebak → terlambat_disadari
```

## 6. Troubleshooting

### A. `No module named streamlit`

Streamlit belum terpasang pada interpreter Python yang digunakan. Jalankan ulang:

```powershell
py -m pip install -r requirements.txt
```

### B. `No module named pyswip`

PySwip belum terpasang. Jalankan:

```powershell
py -m pip install pyswip==0.3.3
```

### C. `PrologNotFoundError` atau SWI-Prolog tidak ditemukan

Periksa:

```powershell
swipl --version
where.exe swipl
```

Jika perintah tidak ditemukan, tambahkan folder `bin` dari instalasi SWI-Prolog ke PATH Windows. Tutup dan buka kembali VS Code setelah memperbarui PATH.

### D. `File Knowledge Base tidak ditemukan`

Pastikan file bernama persis `prolog_kb.pl` dan berada satu folder dengan `kucing_terjebak.py`. Perhatikan ekstensi file agar tidak menjadi `prolog_kb.pl.txt`.

### E. Aplikasi tidak menjalankan kode terbaru

Simpan semua file (`Ctrl + S`), lalu gunakan tombol **Rerun** pada Streamlit atau hentikan server dengan `Ctrl + C` dan jalankan kembali perintah pada bagian 4.

## 7. Catatan validitas hasil

`VALID` berarti query dapat dibuktikan berdasarkan Facts dan Rules di KB aktif. Hasil tersebut bukan jaminan bahwa seluruh fakta atau asumsi model telah terverifikasi di lapangan. Bedakan data bersumber berita, asumsi pemodelan, dan skenario hipotetis ketika menjelaskan hasil.
