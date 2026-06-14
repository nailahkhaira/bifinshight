-- =============================================================================
-- SQL SCHEMA FOR LPBBTI DATABASE (P2P LENDING ANALYTICS INDONESIA 2025)
-- Didesain dengan model Star Schema untuk keperluan Data Warehouse / Business Intelligence.
-- =============================================================================

CREATE DATABASE lpbbti_db;
\c lpbbti_db; -- Untuk PostgreSQL (atau gunakan USE lpbbti_db jika menggunakan MySQL)

-- ═════════════════════════════════════════════════════════════════════════════
-- 1. TABEL DIMENSI
-- ═════════════════════════════════════════════════════════════════════════════

-- Dimensi Waktu
CREATE TABLE dim_waktu (
    id_waktu INT PRIMARY KEY,
    tahun INT NOT NULL,
    bulan VARCHAR(7) NOT NULL, -- Format: YYYY-MM (contoh: 2025-01)
    kuartal VARCHAR(2) NOT NULL, -- Q1, Q2, Q3, Q4
    semester VARCHAR(2) NOT NULL -- S1, S2
);

-- Dimensi Wilayah / Provinsi
CREATE TABLE dim_wilayah (
    id_wilayah INT PRIMARY KEY,
    kode_wilayah VARCHAR(5) UNIQUE NOT NULL,
    nama_wilayah VARCHAR(100) NOT NULL
);

-- Dimensi Kualitas Pembiayaan (Kolektibilitas OJK)
CREATE TABLE dim_kualitas (
    id_kualitas INT PRIMARY KEY,
    kode_kualitas VARCHAR(5) UNIQUE NOT NULL,
    nama_kualitas VARCHAR(50) NOT NULL -- Lancar, Perhatian Khusus, Kurang Lancar, Diragukan, Macet
);

-- Dimensi Gender
CREATE TABLE dim_gender (
    id_gender INT PRIMARY KEY,
    nama_gender VARCHAR(15) NOT NULL -- Laki-laki, Perempuan
);

-- Dimensi Kelompok Usia
CREATE TABLE dim_usia (
    id_usia INT PRIMARY KEY,
    nama_usia VARCHAR(20) NOT NULL -- <=19 Tahun, 19-34 Tahun, 35-54 Tahun, >54 Tahun
);

-- Dimensi Jenis Industri Penerima (Debitur)
CREATE TABLE dim_industri (
    id_jenis_industri INT PRIMARY KEY,
    nama_jenis_industri VARCHAR(50) NOT NULL -- Perseorangan, Badan Usaha
);

-- Dimensi Jenis Kerjasama Finansial
CREATE TABLE dim_kerjasama (
    id_kerjasama INT PRIMARY KEY,
    nama_kerjasama VARCHAR(100) NOT NULL -- Program Pemerintah, Lembaga Jasa Keuangan
);

-- Dimensi Kategori Pemberi Dana (Lender)
CREATE TABLE dim_pemberi (
    id_kategori_pemberi INT PRIMARY KEY,
    kewarganegaraan VARCHAR(20) NOT NULL, -- Dalam Negeri, Luar Negeri
    nama_kategori_pemberi VARCHAR(100) NOT NULL -- Perseorangan, Institusi Perbankan, dll
);


-- ═════════════════════════════════════════════════════════════════════════════
-- 2. TABEL FAKTA (FACT TABLES)
-- ═════════════════════════════════════════════════════════════════════════════

-- Fakta Outstanding per Jenis Industri
CREATE TABLE fact_industri (
    id_waktu INT NOT NULL,
    id_jenis_industri INT NOT NULL,
    jumlah_outstanding BIGINT NOT NULL,
    PRIMARY KEY (id_waktu, id_jenis_industri),
    FOREIGN KEY (id_waktu) REFERENCES dim_waktu(id_waktu) ON DELETE CASCADE,
    FOREIGN KEY (id_jenis_industri) REFERENCES dim_industri(id_jenis_industri) ON DELETE CASCADE
);

-- Fakta Rekening per Jenis Kerjasama
CREATE TABLE fact_kerjasama (
    id_waktu INT NOT NULL,
    id_kerjasama INT NOT NULL,
    jumlah_rekening INT NOT NULL,
    PRIMARY KEY (id_waktu, id_kerjasama),
    FOREIGN KEY (id_waktu) REFERENCES dim_waktu(id_waktu) ON DELETE CASCADE,
    FOREIGN KEY (id_kerjasama) REFERENCES dim_kerjasama(id_kerjasama) ON DELETE CASCADE
);

-- Fakta Outstanding per Kategori Pemberi
CREATE TABLE fact_pemberi (
    id_waktu INT NOT NULL,
    id_kategori_pemberi INT NOT NULL,
    jumlah_outstanding BIGINT NOT NULL,
    PRIMARY KEY (id_waktu, id_kategori_pemberi),
    FOREIGN KEY (id_waktu) REFERENCES dim_waktu(id_waktu) ON DELETE CASCADE,
    FOREIGN KEY (id_kategori_pemberi) REFERENCES dim_pemberi(id_kategori_pemberi) ON DELETE CASCADE
);

-- Fakta Risiko TWP90 per Wilayah
CREATE TABLE fact_twp90 (
    id_waktu INT NOT NULL,
    id_wilayah INT NOT NULL,
    twp90 DECIMAL(5,2) NOT NULL,
    PRIMARY KEY (id_waktu, id_wilayah),
    FOREIGN KEY (id_waktu) REFERENCES dim_waktu(id_waktu) ON DELETE CASCADE,
    FOREIGN KEY (id_wilayah) REFERENCES dim_wilayah(id_wilayah) ON DELETE CASCADE
);

-- Fakta Rekening per Kualitas Kolektibilitas & Gender
CREATE TABLE fact_gender (
    id_waktu INT NOT NULL,
    id_kualitas INT NOT NULL,
    id_gender INT NOT NULL,
    jumlah_rekening INT NOT NULL,
    PRIMARY KEY (id_waktu, id_kualitas, id_gender),
    FOREIGN KEY (id_waktu) REFERENCES dim_waktu(id_waktu) ON DELETE CASCADE,
    FOREIGN KEY (id_kualitas) REFERENCES dim_kualitas(id_kualitas) ON DELETE CASCADE,
    FOREIGN KEY (id_gender) REFERENCES dim_gender(id_gender) ON DELETE CASCADE
);

-- Fakta Rekening per Kualitas Kolektibilitas & Kelompok Usia
CREATE TABLE fact_usia (
    id_waktu INT NOT NULL,
    id_kualitas INT NOT NULL,
    id_usia INT NOT NULL,
    jumlah_rekening INT NOT NULL,
    PRIMARY KEY (id_waktu, id_kualitas, id_usia),
    FOREIGN KEY (id_waktu) REFERENCES dim_waktu(id_waktu) ON DELETE CASCADE,
    FOREIGN KEY (id_kualitas) REFERENCES dim_kualitas(id_kualitas) ON DELETE CASCADE,
    FOREIGN KEY (id_usia) REFERENCES dim_usia(id_usia) ON DELETE CASCADE
);


-- ═════════════════════════════════════════════════════════════════════════════
-- 3. INDEX SETUP UNTUK OPTIMALISASI QUERY DATA WAREHOUSE
-- ═════════════════════════════════════════════════════════════════════════════
CREATE INDEX idx_fact_industri_waktu ON fact_industri(id_waktu);
CREATE INDEX idx_fact_pemberi_waktu ON fact_pemberi(id_waktu);
CREATE INDEX idx_fact_twp90_wilayah ON fact_twp90(id_wilayah);
CREATE INDEX idx_fact_gender_kual ON fact_gender(id_kualitas);
CREATE INDEX idx_fact_usia_kual ON fact_usia(id_kualitas);

-- ═════════════════════════════════════════════════════════════════════════════
-- 4. CONTOH QUERY DATA MART / REPORTING
-- ═════════════════════════════════════════════════════════════════════════════
-- Query Tren Outstanding Bulanan:
-- SELECT w.bulan, SUM(i.jumlah_outstanding) AS total_outstanding
-- FROM fact_industri i
-- JOIN dim_waktu w ON i.id_waktu = w.id_waktu
-- GROUP BY w.bulan ORDER BY w.bulan;
