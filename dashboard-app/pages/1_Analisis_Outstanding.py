"""
=============================================================
 Halaman 1: Analisis Outstanding Pembiayaan LPBBTI
 - Outstanding per kategori pemberi
 - Tren bulanan per jenis industri
 - Perbandingan dalam negeri vs luar negeri
=============================================================
"""

import os
import sys
import streamlit as st
import pandas as pd
import plotly.express as px

# Pastikan folder induk masuk ke sys.path untuk mengimpor utils.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils import load_all_data_v2, render_sidebar, apply_filters, apply_custom_css, render_kpi_card, init_session_state

# ─── Konfigurasi Halaman ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Analisis Outstanding | LPBBTI",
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

# ─── Render Sidebar & Filter ──────────────────────────────────────────────────
render_sidebar(data)

# Terapkan filter ke dataframe relevan
df_pemberi_filtered = apply_filters(data["fact_pemberi"])
df_industri_filtered = apply_filters(data["fact_industri"])

# Tim & Project Info Breadcrumb
st.markdown("""
    <div style="background-color: #f1f5f9; padding: 10px 16px; border-radius: 8px; margin-bottom: 20px; font-size: 0.8rem; color: #475569; border: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
        <div><b>Tugas Besar BI (Milestone 3):</b> Olivia Delisa | Naila Khaira Ahmad | Nabila Nurfatihatul Laila</div>
        <div style="font-weight: 600; color: #0284c7;">Dosen: Ullya Mega Wahyuni, M.Kom</div>
    </div>
""", unsafe_allow_html=True)

# ─── Header Halaman ─────────────────────────────────────────────────────# ─── Perhitungan Metrik - Logika Point-in-Time ─────────────────────────────────
latest_month = df_pemberi_filtered["bulan"].max() if not df_pemberi_filtered.empty else None

if latest_month:
    df_pemberi_latest = df_pemberi_filtered[df_pemberi_filtered["bulan"] == latest_month]
    df_industri_latest = df_industri_filtered[df_industri_filtered["bulan"] == latest_month] if not df_industri_filtered.empty else pd.DataFrame()
    
    # Hitung total outstanding dari sisi penerima (borrower) yang valid (Miliar/Triliun)
    total_outstanding_real = df_industri_latest["jumlah_outstanding"].sum() if not df_industri_latest.empty else 0
    
    # Hitung data pemberi dana (lender) dari tabel fact_pemberi (skala: jumlah rekening)
    total_lender_rekening = df_pemberi_latest["jumlah_outstanding"].sum()
    dn = df_pemberi_latest[df_pemberi_latest["kewarganegaraan"] == "Dalam Negeri"]["jumlah_outstanding"].sum()
    ln = df_pemberi_latest[df_pemberi_latest["kewarganegaraan"] == "Luar Negeri"]["jumlah_outstanding"].sum()
    persen_dn = (dn / total_lender_rekening * 100) if total_lender_rekening > 0 else 0
else:
    total_outstanding_real, total_lender_rekening, dn, ln, persen_dn = 0, 0, 0, 0, 0

# Tampilkan KPI Cards
col1, col2, col3 = st.columns(3)
period_lbl = f"Posisi: {latest_month}" if latest_month else "Tidak ada data"

with col1:
    render_kpi_card(
        title="Total Outstanding Portofolio",
        value=f"Rp {total_outstanding_real/1_000_000:,.2f} T",
        subtitle=period_lbl
    )
with col2:
    render_kpi_card(
        title="Jumlah Rekening Lender",
        value=f"{total_lender_rekening:,.0f} Akun",
        subtitle=f"Posisi: {latest_month}"
    )
with col3:
    render_kpi_card(
        title="Porsi Lender Domestik",
        value=f"{persen_dn:.1f}%",
        subtitle=f"Dalam Negeri: {dn:,.0f} Akun"
    )

st.markdown("")

# ─── Panel Insight Bisnis Dinamis ──────────────────────────────────────────────
if not latest_month:
    insight_html = "<li>Data untuk periode terpilih belum tersedia. Silakan periksa filter Anda.</li>"
else:
    top_lender_cat = df_pemberi_latest.groupby("nama_kategori_pemberi")["jumlah_outstanding"].sum().idxmax() if not df_pemberi_latest.empty else "-"
    top_borrower_ind = df_industri_latest.groupby("nama_jenis_industri")["jumlah_outstanding"].sum().idxmax() if not df_industri_latest.empty else "Perseorangan"
    insight_html = f"""
    <li><b>Total Portofolio Aktif:</b> Nilai total outstanding portofolio industri pada <b>{latest_month}</b> tercatat sebesar <b>Rp {total_outstanding_real/1_000_000:,.2f} T</b>.</li>
    <li><b>Struktur Kewarganegaraan Lender:</b> Jumlah rekening pemberi dana (lender) dalam negeri sangat mendominasi dengan porsi sebesar <b>{persen_dn:.1f}%</b> (<b>{dn:,.0f} Akun</b>), menunjukkan tingkat partisipasi lokal yang solid dibandingkan investor asing (<b>{100-persen_dn:.1f}%</b> atau <b>{ln:,.0f} Akun</b>).</li>
    <li><b>Kategori Lender Teraktif:</b> Kontributor rekening pemberi dana terbesar adalah kategori <b>{top_lender_cat}</b>. Hal ini mengindikasikan segmentasi investor retail/perseorangan yang sangat dominan.</li>
    <li><b>Distribusi Industri Penerima:</b> Penyaluran dana ke <b>{top_borrower_ind}</b> mencatat pertumbuhan yang konsisten dan menjadi motor penggerak utama pertumbuhan outstanding portofolio.</li>
    """

st.markdown(f"""
    <div class="insight-card">
        <div class="insight-header">
            <span>\U0001F4A1</span> <b>Analisis Portofolio & Insight Utama ({st.session_state.get("filter_type", "Bulanan")})</b>
        </div>
        <div class="insight-body">
            <ul>
                {insight_html}
            </ul>
        </div>
    </div>
""", unsafe_allow_html=True)

# ─── Baris 1: Tren per Kategori Pemberi ─────────────────────────────────────────
st.markdown('<div class="section-title">Tren Jumlah Rekening Pemberi Dana Bulanan</div>', unsafe_allow_html=True)
if not df_pemberi_filtered.empty:
    tren_pemberi = df_pemberi_filtered.groupby(["bulan", "nama_kategori_pemberi"])["jumlah_outstanding"].sum().reset_index()
    
    fig_line = px.line(
        tren_pemberi,
        x="bulan",
        y="jumlah_outstanding",
        color="nama_kategori_pemberi",
        markers=True,
        title="Jumlah Rekening Aktif Bulanan per Kategori Pemberi",
        labels={"bulan": "Bulan", "jumlah_outstanding": "Jumlah Rekening", "nama_kategori_pemberi": "Kategori"},
        color_discrete_sequence=px.colors.qualitative.Prism
    )
    fig_line.update_layout(
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        height=380,
        legend=dict(orientation="h", y=-0.15, font=dict(size=9)),
        xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9", tickformat=",.0f"),
        title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
    )
    fig_line.update_traces(line_width=3, marker=dict(size=6))
    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("Pilih data periode di sidebar.")

# ─── Baris 2: Komposisi Perbandingan & Proporsi ─────────────────────────────────
st.markdown('<div class="section-title">Analisis Komposisi Kewarganegaraan Lender</div>', unsafe_allow_html=True)
col_a, col_b = st.columns([3, 2])

with col_a:
    if not df_pemberi_filtered.empty:
        # Bar chart grouped (menggunakan data terbaru)
        bar_kat = df_pemberi_latest.groupby(["nama_kategori_pemberi", "kewarganegaraan"])["jumlah_outstanding"].sum().reset_index()
        bar_kat = bar_kat.sort_values("jumlah_outstanding", ascending=False)
        
        fig_bar = px.bar(
            bar_kat,
            x="nama_kategori_pemberi",
            y="jumlah_outstanding",
            color="kewarganegaraan",
            barmode="group",
            title="Jumlah Rekening per Kategori & Kewarganegaraan",
            labels={"nama_kategori_pemberi": "Kategori Pemberi", "jumlah_outstanding": "Jumlah Rekening", "kewarganegaraan": "Kewarganegaraan"},
            color_discrete_map={"Dalam Negeri": "#1e3a5f", "Luar Negeri": "#38bdf8"}
        )
        fig_bar.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=360,
            xaxis_tickangle=-15,
            legend=dict(orientation="h", y=1.05),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Belum ada data.")

with col_b:
    if not df_pemberi_filtered.empty:
        # Pie chart proporsi (menggunakan data terbaru)
        pie_kewarga = df_pemberi_latest.groupby("kewarganegaraan")["jumlah_outstanding"].sum().reset_index()
        fig_pie = px.pie(
            pie_kewarga,
            values="jumlah_outstanding",
            names="kewarganegaraan",
            hole=0.55,
            title="Proporsi Jumlah Rekening: Domestik vs Asing",
            color_discrete_map={"Dalam Negeri": "#1e3a5f", "Luar Negeri": "#38bdf8"}
        )
        fig_pie.update_layout(
            template="plotly_white",
            margin=dict(l=20, r=20, t=50, b=20),
            height=360,
            legend=dict(orientation="h", y=-0.1),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_pie, use_container_width=True)

# ─── Baris 3: Outstanding per Jenis Industri Penerima ────────────────────────────
st.markdown('<div class="section-title">Distribusi Industri Penerima Dana</div>', unsafe_allow_html=True)
if not df_industri_filtered.empty:
    fig_area = px.area(
        df_industri_filtered.sort_values("bulan"),
        x="bulan",
        y="jumlah_outstanding",
        color="nama_jenis_industri",
        title="Tren Penyaluran Dana: Akun Perseorangan vs Badan Usaha (Miliar Rp)",
        labels={"bulan": "Periode", "jumlah_outstanding": "Outstanding (Rp Juta)", "nama_jenis_industri": "Tipe Penerima"},
        color_discrete_map={"Perseorangan": "#1e3a5f", "Badan Usaha": "#38bdf8"}
    )
    fig_area.update_layout(
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        height=320,
        legend=dict(orientation="h", y=1.05),
        xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9", tickformat=",.0f"),
        title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
    )
    st.plotly_chart(fig_area, use_container_width=True)

# ─── Tabel Detail Data ─────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Tabel Rincian Data Jumlah Rekening per Kategori</div>', unsafe_allow_html=True)
if not df_pemberi_filtered.empty:
    tbl = df_pemberi_filtered.groupby(["bulan", "kewarganegaraan", "nama_kategori_pemberi"])["jumlah_outstanding"].sum().reset_index()
    tbl = tbl.sort_values(["bulan", "jumlah_outstanding"], ascending=[True, False])
    tbl.columns = ["Bulan", "Kewarganegaraan", "Kategori Pemberi", "Jumlah Rekening (Akun)"]
    
    st.dataframe(
        tbl,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Jumlah Rekening (Akun)": st.column_config.NumberColumn(format="%,.0f")
        }
    )

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
    <hr style="margin-top: 30px; margin-bottom: 15px; border-color: #cbd5e1;" />
    <div style="text-align: center; color: #94a3b8; font-size: 0.8rem;">
        Dashboard LPBBTI P2P Lending 2025 | Modul Outstanding Analisis
    </div>
""", unsafe_allow_html=True)
