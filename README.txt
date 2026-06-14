=============================================================================
 DOKUMENTASI DAN PETUNJUK PENJALANAN PROJEK DASHBOARD LPBBTI 2025
=============================================================================

Projek ini adalah aplikasi Dashboard interaktif menggunakan Streamlit untuk memantau data Layanan Pendanaan Bersama Berbasis Teknologi Informasi (LPBBTI) / P2P Lending Indonesia untuk tahun 2025. Data telah diproses menggunakan pipa ETL Pentaho dan disimpan ke database relasional SQL (PostgreSQL/MySQL), serta disediakan dalam bentuk berkas CSV untuk kemudahan portabilitas.

-----------------------------------------------------------------------------
1. STRUKTUR PROJEK
-----------------------------------------------------------------------------
* dashboard-app/
   * .streamlit/
      * config.toml              <- Konfigurasi tema visual Streamlit
   * pages/
      * 1_📈_Analisis_Outstanding.py <- Halaman rincian outstanding dana
      * 2_⚠️_Analisis_Risiko.py      <- Halaman analisis risiko TWP90 wilayah
      * 3_👥_Analisis_Debitur.py       <- Halaman profil demografi debitur
   * app.py                      <- Halaman utama (Overview Dashboard)
   * utils.py                    <- Modul utilitas untuk load data, filter, & styling
   * requirements.txt            <- Daftar dependensi library python
* database-sql/
   * schema.sql                  <- Skema DDL dan pemodelan database relational (Star Schema)
* dataset/
   * dim_*.csv & fact_*.csv      <- Data Master dalam bentuk berkas CSV yang di-load oleh aplikasi
* etl-pipeline/
   * transform.ktr               <- Konfigurasi ETL pipeline menggunakan Pentaho Kettle (XML)
* README.txt                     <- Dokumentasi berkas ini

-----------------------------------------------------------------------------
2. CARA MENJALANKAN APLIKASI DASHBOARD (STREAMLIT)
-----------------------------------------------------------------------------
Aplikasi dijalankan menggunakan Python dengan langkah berikut:

Langkah A: Masuk ke folder dashboard-app
   cd dashboard-app

Langkah B: Install dependensi library
   pip install -r requirements.txt

Langkah C: Jalankan server lokal Streamlit
   streamlit run app.py

Aplikasi secara otomatis akan terbuka di peramban web (browser) Anda di:
   http://localhost:8501

-----------------------------------------------------------------------------
3. SKEMA DATABASE & ETL PIPELINE
-----------------------------------------------------------------------------
* database-sql/schema.sql:
  Berisi pemodelan database data warehouse bertipe Star Schema dengan 8 tabel dimensi (waktu, wilayah, kualitas, gender, usia, industri, kerjasama, pemberi) dan 6 tabel fakta. Skema ini dioptimalkan dengan penambahan index pada kunci-kunci referensi.

* etl-pipeline/transform.ktr:
  File XML Pentaho Kettle PDI yang mendefinisikan langkah transformasi:
  1. "CSV file input" membaca data mentah dari folder dataset/.
  2. "Select values" melakukan sinkronisasi tipe data (mapping metadata).
  3. "Table output" memuat data hasil pembersihan langsung ke tabel relasional database.

-----------------------------------------------------------------------------
4. FITUR UTAMA DASHBOARD
-----------------------------------------------------------------------------
* Sidebar Terpadu: Filter tanggal (bulan), kuartal, dan semester secara global. State filter dipertahankan saat berpindah halaman.
* KPI Cards Premium: Menampilkan Total Outstanding, Rekening Aktif, TWP90 Rerata Nasional, dan Tingkat Kepatuhan OJK.
* Visualisasi Modern (Plotly):
  - Halaman Utama: Tren outstanding bulanan, komposisi industri, peta 10 risiko tertinggi, dan tren kemitraan.
  - Portofolio Outstanding: Tren lender domestik vs asing dan area chart segmentasi akun korporat/perseorangan.
  - Risiko Kredit: Heatmap tingkat risiko bulanan wilayah, dan diagram klasifikasi kepatuhan batas OJK (maksimal 5%).
  - Demografi Debitur: Segmentasi kualitas pengembalian berdasarkan gender dan rentang usia.
* Tabel Data Dinamis: Ringkasan data tabular yang responsif sesuai filter sidebar.
