"""
=============================================================
 Halaman 5: Dokumentasi Perancangan Sistem Business Intelligence (Milestone 3)
 - Identitas Tim & Dosen Pengampu
 - Arsitektur Logikal & Fisik
 - Perancangan Data Warehouse & Star Schema
 - ETL Design (Pentaho Data Integration)
=============================================================
"""

import os
import sys
import streamlit as st

# Pastikan folder induk masuk ke sys.path untuk mengimpor utils.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils import load_all_data_v2, render_sidebar, apply_custom_css, init_session_state

# ─── Konfigurasi Halaman ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dokumentasi Sistem BI | LPBBTI",
    layout="wide"
)

# Terapkan CSS kustom
apply_custom_css()

# ─── Muat Data ────────────────────────────────────────────────────────────────
try:
    data = load_all_data_v2()
    init_session_state(data)
except Exception as e:
    st.error(f"Gagal memuat data: {e}")
    st.stop()

# ─── Render Sidebar ──────────────────────────────────────────────────────────
render_sidebar(data)

# Tim & Project Info Breadcrumb
st.markdown("""
    <div style="background-color: #f1f5f9; padding: 10px 16px; border-radius: 8px; margin-bottom: 20px; font-size: 0.8rem; color: #475569; border: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
        <div><b>Tugas Besar BI (Milestone 3):</b> Olivia Delisa | Naila Khaira Ahmad | Nabila Nurfatihatul Laila</div>
        <div style="font-weight: 600; color: #0284c7;">Dosen: Ullya Mega Wahyuni, M.Kom</div>
    </div>
""", unsafe_allow_html=True)

# ─── Header Halaman ───────────────────────────────────────────────────────────
st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="color: #0f172a; font-weight: 850; margin-bottom: 5px; letter-spacing: -0.02em;">Dokumentasi Perancangan Sistem BI</h1>
        <p style="color: #64748b; font-size: 1.05rem; margin-top: 0; font-weight: 500;">
            Dokumen resmi perancangan arsitektur, pemodelan dimensional data mart, dan desain pipa ETL LPBBTI 2025.
        </p>
    </div>
""", unsafe_allow_html=True)

# ─── TABS DOKUMENTASI ────────────────────────────────────────────────────────
tab_identitas, tab_justification, tab_arsitektur, tab_warehouse, tab_etl = st.tabs([
    "\U0001F4C2 Identitas Tim & Proyek",
    "\U0001F4DD Justifikasi & Perencanaan",
    "\U0001F3DB Perancangan Arsitektur",
    "\U0001F4CA Pemodelan Data Warehouse",
    "\u2699 ETL Pipeline Design"
])

# ─── TAB 1: IDENTITAS TIM & PROYEK ──────────────────────────────────────────
with tab_identitas:
    st.markdown('<div class="section-title">Lembar Sampul Dokumentasi Tugas Besar</div>', unsafe_allow_html=True)
    
    # Selector untuk Milestone
    selected_milestone = st.selectbox(
        "Pilih Dokumen Lembar Sampul:",
        ["Lembar Sampul A-3 (Milestone 3 - Design)", "Lembar Sampul A-1 (Milestone 1 - Justification & Planning)"]
    )
    
    if "A-1" in selected_milestone:
        st.markdown("""
        <div style="border: 2px solid #3b82f6; border-radius: 12px; padding: 25px; background-color: #ffffff; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); margin-bottom: 25px;">
            <div style="text-align: center; margin-bottom: 20px;">
                <h3 style="margin: 0; color: #1e3a5f; font-weight: 850; font-size: 1.4rem;">DOKUMENTASI TUGAS BESAR</h3>
                <h4 style="margin: 5px 0 0 0; color: #3b82f6; font-weight: 700; font-size: 1.1rem; text-transform: uppercase;">LEMBAR SAMPUL DOKUMEN A-1</h4>
            </div>
            <hr style="border-color: #e2e8f0; margin-bottom: 20px;" />
            
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 25px; font-size: 0.9rem;">
                <tr>
                    <td style="padding: 8px; font-weight: bold; width: 30%; color: #475569; border-bottom: 1px solid #f1f5f9;">Judul Dokumen</td>
                    <td style="padding: 8px; color: #0f172a; border-bottom: 1px solid #f1f5f9;"><b>Milestone 1 - Justification & Planning</b></td>
                </tr>
                <tr>
                    <td style="padding: 8px; font-weight: bold; color: #475569; border-bottom: 1px solid #f1f5f9;">Nama Berkas</td>
                    <td style="padding: 8px; color: #0f172a; border-bottom: 1px solid #f1f5f9;">Milestone 1 - Justification & Planning</td>
                </tr>
                <tr>
                    <td style="padding: 8px; font-weight: bold; color: #475569; border-bottom: 1px solid #f1f5f9;">Tanggal Diserahkan</td>
                    <td style="padding: 8px; color: #0f172a; border-bottom: 1px solid #f1f5f9;">Selasa, 12 Mei 2026</td>
                </tr>
                <tr>
                    <td style="padding: 8px; font-weight: bold; color: #475569; border-bottom: 1px solid #f1f5f9;">Jumlah Halaman</td>
                    <td style="padding: 8px; color: #0f172a; border-bottom: 1px solid #f1f5f9;">19 Halaman</td>
                </tr>
            </table>
            
            <h4 style="color: #1e3a5f; margin-bottom: 10px; font-weight: 700; font-size: 1.05rem;">Tim Penyusunan</h4>
            <table style="width:100%; border-collapse: collapse; margin-bottom: 25px; border: 1px solid #e2e8f0; font-size: 0.875rem;">
                <thead>
                    <tr style="background-color: #f8fafc; border-bottom: 2px solid #e2e8f0; text-align: left;">
                        <th style="padding: 10px; font-weight: 700; width: 8%;">No</th>
                        <th style="padding: 10px; font-weight: 700; width: 35%;">Nama</th>
                        <th style="padding: 10px; font-weight: 700; width: 20%;">NIM</th>
                        <th style="padding: 10px; font-weight: 700; width: 22%;">Peran</th>
                        <th style="padding: 10px; text-align: center; font-weight: 700; width: 15%;">Tanda Tangan</th>
                    </tr>
                </thead>
                <tbody>
                    <tr style="border-bottom: 1px solid #e2e8f0;">
                        <td style="padding: 10px;">1</td>
                        <td style="padding: 10px; font-weight: 600;">Olivia Delisa</td>
                        <td style="padding: 10px;">2311527001</td>
                        <td style="padding: 10px;">Ketua Tim</td>
                        <td style="padding: 10px; text-align: center; color: #16a34a; font-weight: bold;">\u2714 Terverifikasi</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                        <td style="padding: 10px;">2</td>
                        <td style="padding: 10px; font-weight: 600;">Naila Khaira Ahmad</td>
                        <td style="padding: 10px;">2311523035</td>
                        <td style="padding: 10px;">Anggota</td>
                        <td style="padding: 10px; text-align: center; color: #16a34a; font-weight: bold;">\u2714 Terverifikasi</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #e2e8f0;">
                        <td style="padding: 10px;">3</td>
                        <td style="padding: 10px; font-weight: 600;">Nabila Nurfatihatul Laila</td>
                        <td style="padding: 10px;">2311522023</td>
                        <td style="padding: 10px;">Anggota</td>
                        <td style="padding: 10px; text-align: center; color: #16a34a; font-weight: bold;">\u2714 Terverifikasi</td>
                    </tr>
                </tbody>
            </table>
            
            <h4 style="color: #1e3a5f; margin-bottom: 10px; font-weight: 700; font-size: 1.05rem;">Dosen Pengampu</h4>
            <div style="background-color: #f8fafc; padding: 15px; border-radius: 8px; border: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <span style="font-weight: 700; color: #0f172a; display: block;">Ullya Mega Wahyuni, M.Kom</span>
                    <span style="font-size: 0.8rem; color: #64748b; display: block;">NIP. 199011032019032008</span>
                </div>
                <div style="text-align: center; color: #16a34a; font-weight: bold;">
                    \u2714 Disetujui
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="border: 2px solid #38bdf8; border-radius: 12px; padding: 25px; background-color: #ffffff; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); margin-bottom: 25px;">
            <div style="text-align: center; margin-bottom: 20px;">
                <h3 style="margin: 0; color: #1e3a5f; font-weight: 850; font-size: 1.4rem;">DOKUMENTASI TUGAS BESAR</h3>
                <h4 style="margin: 5px 0 0 0; color: #38bdf8; font-weight: 700; font-size: 1.1rem; text-transform: uppercase;">LEMBAR SAMPUL DOKUMEN A-3</h4>
            </div>
            <hr style="border-color: #e2e8f0; margin-bottom: 20px;" />
            
            <table style="width: 100%; border-collapse: collapse; margin-bottom: 25px; font-size: 0.9rem;">
                <tr>
                    <td style="padding: 8px; font-weight: bold; width: 30%; color: #475569; border-bottom: 1px solid #f1f5f9;">Judul Dokumen</td>
                    <td style="padding: 8px; color: #0f172a; border-bottom: 1px solid #f1f5f9;"><b>Milestone 3 - Design</b></td>
                </tr>
                <tr>
                    <td style="padding: 8px; font-weight: bold; color: #475569; border-bottom: 1px solid #f1f5f9;">Nama Berkas</td>
                    <td style="padding: 8px; color: #0f172a; border-bottom: 1px solid #f1f5f9;">Milestone 3.docx</td>
                </tr>
                <tr>
                    <td style="padding: 8px; font-weight: bold; color: #475569; border-bottom: 1px solid #f1f5f9;">Tanggal Diserahkan</td>
                    <td style="padding: 8px; color: #0f172a; border-bottom: 1px solid #f1f5f9;">25 Mei 2026</td>
                </tr>
                <tr>
                    <td style="padding: 8px; font-weight: bold; color: #475569; border-bottom: 1px solid #f1f5f9;">Jumlah Halaman</td>
                    <td style="padding: 8px; color: #0f172a; border-bottom: 1px solid #f1f5f9;">15 Halaman</td>
                </tr>
            </table>
            
            <h4 style="color: #1e3a5f; margin-bottom: 10px; font-weight: 700; font-size: 1.05rem;">Tim Penyusunan</h4>
            <table style="width:100%; border-collapse: collapse; margin-bottom: 25px; border: 1px solid #e2e8f0; font-size: 0.875rem;">
                <thead>
                    <tr style="background-color: #f8fafc; border-bottom: 2px solid #e2e8f0; text-align: left;">
                        <th style="padding: 10px; font-weight: 700; width: 8%;">No</th>
                        <th style="padding: 10px; font-weight: 700; width: 35%;">Nama</th>
                        <th style="padding: 10px; font-weight: 700; width: 20%;">NIM</th>
                        <th style="padding: 10px; font-weight: 700; width: 22%;">Peran</th>
                        <th style="padding: 10px; text-align: center; font-weight: 700; width: 15%;">Tanda Tangan</th>
                    </tr>
                </thead>
                <tbody>
                    <tr style="border-bottom: 1px solid #e2e8f0;">
                        <td style="padding: 10px;">1</td>
                        <td style="padding: 10px; font-weight: 600;">Olivia Delisa</td>
                        <td style="padding: 10px;">2311527001</td>
                        <td style="padding: 10px;">Ketua Tim / Business Analyst & DW Designer</td>
                        <td style="padding: 10px; text-align: center; color: #16a34a; font-weight: bold;">\u2714 Terverifikasi</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                        <td style="padding: 10px;">2</td>
                        <td style="padding: 10px; font-weight: 600;">Naila Khaira Ahmad</td>
                        <td style="padding: 10px;">2311523035</td>
                        <td style="padding: 10px;">Anggota / ETL Developer</td>
                        <td style="padding: 10px; text-align: center; color: #16a34a; font-weight: bold;">\u2714 Terverifikasi</td>
                    </tr>
                    <tr style="border-bottom: 1px solid #e2e8f0;">
                        <td style="padding: 10px;">3</td>
                        <td style="padding: 10px; font-weight: 600;">Nabila Nurfatihatul Laila</td>
                        <td style="padding: 10px;">2311522023</td>
                        <td style="padding: 10px;">Anggota / BI Dashboard Developer</td>
                        <td style="padding: 10px; text-align: center; color: #16a34a; font-weight: bold;">\u2714 Terverifikasi</td>
                    </tr>
                </tbody>
            </table>
            
            <h4 style="color: #1e3a5f; margin-bottom: 10px; font-weight: 700; font-size: 1.05rem;">Dosen Pengampu</h4>
            <div style="background-color: #f8fafc; padding: 15px; border-radius: 8px; border: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <span style="font-weight: 700; color: #0f172a; display: block;">Ullya Mega Wahyuni, M.Kom</span>
                    <span style="font-size: 0.8rem; color: #64748b; display: block;">NIP. 199011032019032008</span>
                </div>
                <div style="text-align: center; color: #16a34a; font-weight: bold;">
                    \u2714 Disetujui
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ─── TAB 2: JUSTIFIKASI & PERENCANAAN ────────────────────────────────────────
with tab_justification:
    st.markdown('<div class="section-title">Milestone 1 - Justification & Planning</div>', unsafe_allow_html=True)
    
    st.markdown("""
    ### 4.1 Justifikasi Bisnis & Kebutuhan Proyek
    Industri Layanan Pendanaan Bersama Berbasis Teknologi Informasi (LPBBTI) atau pinjaman online legal di Indonesia mengalami pertumbuhan yang sangat pesat. Namun, di balik pertumbuhan tersebut, terdapat peningkatan risiko gagal bayar yang ditunjukkan oleh rasio TWP90 di berbagai wilayah dan segmen masyarakat.
    
    Saat ini, data terkait industri LPBBTI tersedia dalam berbagai dataset yang terpisah (data wilayah, demografi, kualitas pembiayaan, dan aktivitas transaksi). Kondisi ini menyebabkan proses analisis menjadi kurang efisien karena masih dilakukan secara manual dan tidak terintegrasi.
    
    <b>Solusi BI yang Diusulkan:</b>
    Pengembangan sistem Business Intelligence (BI) berupa dashboard analitik interaktif yang mampu mengintegrasikan berbagai sumber data LPBBTI ke dalam satu platform terpadu menggunakan database PostgreSQL dan proses ETL Pentaho Data Integration.
    """)
    
    st.markdown("### Tabel 1. Business Case Assessment Report")
    st.markdown("""
    <table style="width:100%; border-collapse: collapse; border: 1px solid #e2e8f0; font-size: 0.85rem; margin-bottom: 25px;">
        <thead>
            <tr style="background-color: #0f172a; color: white;">
                <th style="padding: 10px; width: 5%;">No</th>
                <th style="padding: 10px; width: 30%;">Assessment Area</th>
                <th style="padding: 10px; width: 65%;">Description</th>
            </tr>
        </thead>
        <tbody>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 10px; text-align: center;">1</td>
                <td style="padding: 10px; font-weight: bold;">Strategic Business Goals</td>
                <td style="padding: 10px;">• Meningkatkan kualitas pengawasan fintech lending secara berkelanjutan.<br>• Mempercepat pengambilan keputusan berbasis data bagi regulator (OJK).<br>• Melindungi masyarakat dari risiko gagal bayar.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 10px; text-align: center;">2</td>
                <td style="padding: 10px; font-weight: bold;">Objectives of proposed BI</td>
                <td style="padding: 10px;">• Menyediakan dashboard analitik yang akurat, terintegrasi, dan real-time.<br>• Memvisualisasikan KPI utama seperti TWP90, pertumbuhan outstanding, dan kualitas pembiayaan.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 10px; text-align: center;">3</td>
                <td style="padding: 10px; font-weight: bold;">Statement of Business Need</td>
                <td style="padding: 10px;"><b>Problem:</b> Data tersebar di berbagai sumber, analisis masih manual, dan sulit memantau tren risiko gagal bayar secara cepat.<br><b>Opportunity:</b> BI memungkinkan integrasi data untuk menghasilkan early warning system tingkat wilayah.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 10px; text-align: center;">4</td>
                <td style="padding: 10px; font-weight: bold;">Cost-Benefit Analysis</td>
                <td style="padding: 10px;"><b>Estimated Cost:</b> Menggunakan PC kantor & Software Open Source (PostgreSQL, Pentaho), Biaya operasional ± Rp 200.000 - Rp 500.000.<br><b>Benefit:</b> Efisiensi waktu, akurasi data, ROI tinggi, Net Benefit positif.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 10px; text-align: center;">5</td>
                <td style="padding: 10px; font-weight: bold;">Recommendations</td>
                <td style="padding: 10px;">• Standardisasi format data LPBBTI.<br>• Pembangunan data warehouse terintegratif.<br>• Otomatisasi proses ETL dan penetapan KPI utama industri.</td>
            </tr>
        </tbody>
    </table>
    """, unsafe_allow_html=True)
    
    st.markdown("### Evaluasi Kesiapan Infrastruktur & Rekomendasi")
    
    col_inf1, col_inf2 = st.columns(2)
    with col_inf1:
        st.markdown("""
        #### Kebutuhan Infrastruktur Teknis
        - **Hardware:** Processor minimal Intel Core i5, RAM minimal 8 GB (Rekomendasi upgrade 16 GB), SSD minimal 512 GB.
        - **Sistem Operasi:** Windows 11 64-bit / Windows Server.
        - **DBMS:** PostgreSQL sebagai penyimpanan Data Mart, MySQL untuk data operasional.
        - **ETL Tools:** Pentaho Data Integration (PDI) / SQL Server Integration Services (SSIS).
        - **BI Tools:** Streamlit Dashboard & Microsoft Power BI.
        """)
    with col_inf2:
        st.markdown("""
        #### Kesiapan Non-Teknis & Perbaikan
        - **Roles:** Cukup siap, disarankan menunjuk PIC data & administrator sistem.
        - **Data Quality:** Belum siap, perlu penerapan data cleansing & validation rules saat ETL.
        - **Testing:** Cukup siap, perlu pembuatan SOP testing dan pendokumentasian skenario uji.
        - **Organizational Readiness:** Tahap awal, disarankan pelatihan intensif bagi user.
        """)
        
    st.markdown("### Rencana Proyek (Project Planning)")
    st.markdown("""
    <table style="width:100%; border-collapse: collapse; border: 1px solid #e2e8f0; font-size: 0.85rem;">
        <thead>
            <tr style="background-color: #0f172a; color: white;">
                <th style="padding: 10px; width: 25%;">Planning Area</th>
                <th style="padding: 10px; width: 40%;">Perencanaan Proyek</th>
                <th style="padding: 10px; width: 35%;">Output yang Diharapkan</th>
            </tr>
        </thead>
        <tbody>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 10px; font-weight: bold;">Project Scope</td>
                <td style="padding: 10px;">Integrasi data publik OJK untuk memetakan risiko gagal bayar (TWP90) dan outstanding pembiayaan LPBBTI.</td>
                <td style="padding: 10px;">Dashboard risiko & pertumbuhan fintech lending.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 10px; font-weight: bold;">Functional Deliverables</td>
                <td style="padding: 10px;">Dashboard KPI, peta sebaran risiko per provinsi, perbandingan syariah vs konvensional, dan forecasting.</td>
                <td style="padding: 10px;">Visualisasi interaktif dan laporan analitis siap pakai.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 10px; font-weight: bold;">Historical Requirements</td>
                <td style="padding: 10px;">Data bulanan resmi OJK selama periode tahun 2025.</td>
                <td style="padding: 10px;">Tren historis 12 bulan berjalan.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 10px; font-weight: bold;">User Roles & Access</td>
                <td style="padding: 10px;">Admin (kelola ETL/Database), Analis OJK (analisis mendalam), Pimpinan OJK (pantau KPI).</td>
                <td style="padding: 10px;">Pembatasan hak akses berbasis level organisasi.</td>
            </tr>
        </tbody>
    </table>
    """, unsafe_allow_html=True)

# ─── TAB 2: PERANCANGAN ARSITEKTUR ──────────────────────────────────────────
with tab_arsitektur:
    st.markdown('<div class="section-title">Perancangan Arsitektur Business Intelligence</div>', unsafe_allow_html=True)
    st.write("Perancangan arsitektur dirancang untuk mengintegrasikan dataset terpisah dari OJK menjadi data mart yang konsisten dan teroptimasi.")
    
    # 1. Arsitektur Logikal
    st.markdown("### 4.4.1.1 Arsitektur Logikal")
    st.write("Menggambarkan hubungan konseptual antar komponen BI tanpa memperhatikan implementasi teknologi.")
    
    st.markdown("""
    <table style="width:100%; border-collapse: collapse; margin-bottom: 25px; border: 1px solid #e2e8f0; font-size: 0.875rem;">
        <thead>
            <tr style="background-color: #0f172a; color: white; text-align: left;">
                <th style="padding: 12px; width: 15%;">Komponen</th>
                <th style="padding: 12px; width: 35%;">Deskripsi Logikal</th>
                <th style="padding: 12px; width: 50%;">Operasi & Aktivitas</th>
            </tr>
        </thead>
        <tbody>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 12px; font-weight: bold;">Data Source</td>
                <td style="padding: 12px;">Dataset Resmi OJK (Excel / CSV)</td>
                <td style="padding: 12px;">Membaca data Transaksi LPBBTI, TWP90 wilayah, kualitas pembiayaan, demografi usia, dan jenis kelamin.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 12px; font-weight: bold;">ETL Process</td>
                <td style="padding: 12px;">Ekstraksi & Transformasi Dimensional</td>
                <td style="padding: 12px;">Mengambil data mentah, melakukan pembersihan data null/blank, serta melakukan merging dataset berdasarkan kunci waktu (Bulan) dan wilayah (Provinsi).</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 12px; font-weight: bold;">Preprocessing</td>
                <td style="padding: 12px;">Konsolidasi & Standardisasi Atribut</td>
                <td style="padding: 12px;">Penyamaan format nama wilayah (DKI Jakarta, Jawa Barat, dll.) dan memetakan data lookup surrogate keys.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 12px; font-weight: bold;">Data Mart</td>
                <td style="padding: 12px;">Data Warehouse Star Schema</td>
                <td style="padding: 12px;">Menyimpan relasi tabel fakta Fact_LPBBTI dengan 6 tabel dimensi (waktu, wilayah, gender, usia, layanan, kualitas).</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 12px; font-weight: bold;">Implementation</td>
                <td style="padding: 12px;">Visualisasi & Analitik (Streamlit)</td>
                <td style="padding: 12px;">Dashboard BI interaktif untuk monitoring KPI, risiko kredit, demografi, forecasting, dan klasterisasi wilayah.</td>
            </tr>
        </tbody>
    </table>
    """, unsafe_allow_html=True)
    
    # 2. Arsitektur Fisik
    st.markdown("### 4.4.1.2 Arsitektur Fisik")
    st.write("Menjelaskan implementasi teknologi nyata yang digunakan dalam pembangunan sistem BI.")
    
    st.markdown("""
    <table style="width:100%; border-collapse: collapse; border: 1px solid #e2e8f0; font-size: 0.875rem;">
        <thead>
            <tr style="background-color: #0f172a; color: white; text-align: left;">
                <th style="padding: 12px; width: 20%;">Tahap</th>
                <th style="padding: 12px; width: 25%;">Teknologi / Tools</th>
                <th style="padding: 12px; width: 55%;">Implementasi Fisik & Fungsi</th>
            </tr>
        </thead>
        <tbody>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 12px; font-weight: bold;">Data Source</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">File Excel & CSV (.xlsx/.csv)</td>
                <td style="padding: 12px;">Data statistik publik Otoritas Jasa Keuangan yang disimpan di direktori lokal / dataset.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 12px; font-weight: bold;">ETL Process & Prep</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">Pentaho Data Integration (PDI)</td>
                <td style="padding: 12px;">Komponen visual PDI (Excel Input, Multiway Merge Join, Value Mapper, Table Output) untuk melakukan pipeline otomatisasi.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 12px; font-weight: bold;">Data Mart Storage</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">PostgreSQL (Database)</td>
                <td style="padding: 12px;">Penyimpanan relasional terstruktur yang dioptimasi dengan indexing kunci asing (Foreign Keys) untuk mempercepat load.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 12px; font-weight: bold;">BI & Analytics App</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">Streamlit BI Web App (Python)</td>
                <td style="padding: 12px;">Membaca data mart, mengolah filter reaktif, menghitung metrik, serta menyajikan visualisasi Plotly interaktif secara local-hosted.</td>
            </tr>
        </tbody>
    </table>
    """, unsafe_allow_html=True)

# ─── TAB 3: PEMODELAN DATA WAREHOUSE ────────────────────────────────────────
with tab_warehouse:
    st.markdown('<div class="section-title">Perancangan Data Warehouse & Mart (Kimball Method)</div>', unsafe_allow_html=True)
    
    st.markdown("""
    #### 4.4.2.1 Pemilihan Proses Bisnis
    - **Proses Bisnis:** Monitoring dan Analisis Industri Layanan Pendanaan Bersama Berbasis Teknologi Informasi (LPBBTI).
    - **Tujuan:** Memantau perkembangan outstanding, mengukur kepatuhan OJK, menganalisis risiko kredit TWP90, dan segmentasi peminjam.
    
    #### 4.4.2.2 Penentuan Grain Data
    > **Definisi Grain:** *Satu baris data pada tabel fakta merepresentasikan data agregasi per bulan, per wilayah (provinsi), dan per kategori analisis (Usia, Gender, Layanan, Kualitas).*
    """, unsafe_allow_html=True)
    
    st.markdown("#### 4.4.2.3 Pemilihan Tabel Dimensi")
    st.markdown("""
    <table style="width:100%; border-collapse: collapse; margin-bottom: 25px; border: 1px solid #e2e8f0; font-size: 0.85rem;">
        <tr style="background-color: #f8fafc; border-bottom: 1px solid #e2e8f0; font-weight: bold;">
            <td style="padding: 10px;">Nama Dimensi</td>
            <td style="padding: 10px;">Kolom Atribut</td>
            <td style="padding: 10px;">Deskripsi</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 10px; font-weight: bold;">Dimensi Waktu (Dim_Waktu)</td>
            <td style="padding: 10px;">id_waktu, bulan, kuartal, semester, tahun</td>
            <td style="padding: 10px;">Menyimpan runtun periode pelaporan (bulanan tahun 2025).</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
            <td style="padding: 10px; font-weight: bold;">Dimensi Wilayah (Dim_Wilayah)</td>
            <td style="padding: 10px;">id_wilayah, nama_wilayah (provinsi)</td>
            <td style="padding: 10px;">Menyimpan pembagian wilayah geografis DATI1 Indonesia.</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 10px; font-weight: bold;">Dimensi Gender (Dim_Gender)</td>
            <td style="padding: 10px;">id_gender, nama_gender (Laki-laki/Perempuan)</td>
            <td style="padding: 10px;">Kategori jenis kelamin penerima dana.</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
            <td style="padding: 10px; font-weight: bold;">Dimensi Usia (Dim_Usia)</td>
            <td style="padding: 10px;">id_usia, nama_usia (Kelompok Umur)</td>
            <td style="padding: 10px;">Kategori kelompok umur debitur (misal: 19-34 Tahun).</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0;">
            <td style="padding: 10px; font-weight: bold;">Dimensi Kemitraan (Dim_Kerjasama)</td>
            <td style="padding: 10px;">id_kerjasama, nama_kerjasama</td>
            <td style="padding: 10px;">Kategori kerjasama lembaga keuangan / program pemerintah.</td>
        </tr>
        <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
            <td style="padding: 10px; font-weight: bold;">Dimensi Kualitas (Dim_Kualitas)</td>
            <td style="padding: 10px;">id_kualitas, nama_kualitas (Kolektibilitas)</td>
            <td style="padding: 10px;">Kolektibilitas pengembalian pinjaman (Lancar - Macet).</td>
        </tr>
    </table>
    """, unsafe_allow_html=True)

    st.markdown("#### 4.4.2.3 Struktur Tabel Fakta (Fact_LPBBTI / Fact Tables)")
    st.markdown("""
    Dalam arsitektur fisik, data dipecah ke beberapa tabel fakta yang saling terintegrasi (Star Schema):
    1. **Fact_Industri:** Menganalisis outstanding pembiayaan bulanan per kategori industri/segmen penerima.
    2. **Fact_TWP90:** Menganalisis rasio kredit macet (TWP90) per wilayah (provinsi) per bulan.
    3. **Fact_Gender & Fact_Usia:** Menyimpan metrik jumlah rekening aktif berdasarkan segmentasi kualitas pengembalian dana.
    4. **Fact_Pemberi:** Menyimpan outstanding berdasarkan asal kewarganegaraan lender (domestik vs asing).
    5. **Fact_Kerjasama:** Menyimpan jumlah akun pembiayaan yang bekerjasama dengan pemerintah / LJK.
    
    Relasi antar tabel fakta dan dimensi divisualisasikan dalam pemodelan data mart di PostgreSQL.
    """, unsafe_allow_html=True)

# ─── TAB 4: ETL DESIGN ──────────────────────────────────────────────────────
with tab_etl:
    st.markdown('<div class="section-title">Extract, Transform, Load (ETL) Pipeline Design</div>', unsafe_allow_html=True)
    st.write("Proses ETL digunakan untuk membersihkan data mentah dari OJK dan memuatnya secara terstruktur ke database.")
    
    st.markdown("""
    <table style="width:100%; border-collapse: collapse; border: 1px solid #e2e8f0; font-size: 0.85rem;">
        <thead>
            <tr style="background-color: #0f172a; color: white; text-align: left;">
                <th style="padding: 12px; width: 15%;">Tahapan</th>
                <th style="padding: 12px; width: 25%;">Komponen Pentaho PDI</th>
                <th style="padding: 12px; width: 60%;">Aktivitas Pemrosesan & Transformasi</th>
            </tr>
        </thead>
        <tbody>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 12px; font-weight: bold;">Extract</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">Excel Input / CSV File Input</td>
                <td style="padding: 12px;">Mengekstrak data transaksi, TWP90, gender, usia, dan kerjasama dari berkas mentah OJK.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 12px; font-weight: bold;">Staging Area</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">Row Stream Pipeline</td>
                <td style="padding: 12px;">Menampung aliran data mentah dalam memori sementara pipa kerja Pentaho.</td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 12px; font-weight: bold;">Cleaning</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">If Field Value is Null / Mapper</td>
                <td style="padding: 12px;">
                    1. Mengisi nilai null/kosong dengan nilai default 0.<br>
                    2. Standardisasi nama provinsi (misal: "D.I. Yogyakarta" -> "DI Yogyakarta").
                </td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0; background-color: #f8fafc;">
                <td style="padding: 12px; font-weight: bold;">Transform</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">Multiway Merge Join / Lookup</td>
                <td style="padding: 12px;">
                    1. Melakukan penggabungan multi-tabel berdasarkan kunci ID Waktu dan ID Wilayah.<br>
                    2. Konversi tipe data string angka menjadi BigNumber.<br>
                    3. Lookup Surrogate Keys dari tabel dimensi terkait.
                </td>
            </tr>
            <tr style="border-bottom: 1px solid #e2e8f0;">
                <td style="padding: 12px; font-weight: bold;">Load</td>
                <td style="padding: 12px; font-weight: 600; color: #0284c7;">Table Output / Insert/Update</td>
                <td style="padding: 12px;">Memuat data bersih dan terstruktur langsung ke dalam tabel fakta di PostgreSQL.</td>
            </tr>
        </tbody>
    </table>
    """, unsafe_allow_html=True)

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
    <hr style="margin-top: 30px; margin-bottom: 15px; border-color: #cbd5e1;" />
    <div style="display: flex; justify-content: space-between; align-items: center; color: #94a3b8; font-size: 0.8rem;">
        <div>Dashboard LPBBTI P2P Lending - Milestone 3 Design © 2026</div>
        <div>Fakultas Teknologi Informasi - Universitas Andalas</div>
    </div>
""", unsafe_allow_html=True)
