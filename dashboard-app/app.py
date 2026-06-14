"""
=============================================================
 Dashboard LPBBTI (Layanan Pendanaan Bersama Berbasis Teknologi Informasi)
 Analisis Data Pembiayaan P2P Lending Indonesia - Tahun 2025
=============================================================
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils import load_all_data_v2, render_sidebar, apply_filters, apply_custom_css, render_kpi_card

# ─── Konfigurasi Halaman Streamlit ───────────────────────────────────────────────
st.set_page_config(
    page_title="Overview Dashboard LPBBTI 2025",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Terapkan gaya kustom CSS
apply_custom_css()

# ─── Muat Semua Data dari CSV ──────────────────────────────────────────────────
try:
    data = load_all_data_v2()
except Exception as e:
    st.error(f"Gagal memuat data: {e}")
    st.stop()

# ─── Render Sidebar dan Filter ──────────────────────────────────────────────────
render_sidebar(data)

# Terapkan filter ke dataframe utama
df_industri_filtered = apply_filters(data["fact_industri"])
df_gender_filtered = apply_filters(data["fact_gender"])
df_twp90_filtered = apply_filters(data["fact_twp90"])
df_kerjasama_filtered = apply_filters(data["fact_kerjasama"])

# ─── Header Dashboard Overview ─────────────────────────────────────────────────
st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="color: #1e3a5f; font-weight: 800; margin-bottom: 5px;">Dashboard Utama LPBBTI Indonesia 2025</h1>
        <p style="color: #64748b; font-size: 1.05rem; margin-top: 0;">
            Monitoring komprehensif atas penyaluran pembiayaan, risiko wanprestasi (TWP90), dan profil debitur P2P Lending nasional.
        </p>
    </div>
""", unsafe_allow_html=True)

# ─── Perhitungan Metrik Utama (KPI) ────────────────────────────────────────────
total_outstanding = df_industri_filtered["jumlah_outstanding"].sum() if not df_industri_filtered.empty else 0
total_rekening = df_gender_filtered["jumlah_rekening"].sum() if not df_gender_filtered.empty else 0
avg_twp90 = df_twp90_filtered["twp90"].mean() if not df_twp90_filtered.empty else 0

# Hitung rekening lancar
if not df_gender_filtered.empty:
    rekening_lancar = df_gender_filtered[df_gender_filtered["nama_kualitas"] == "Pendanaan Lancar"]["jumlah_rekening"].sum()
    pct_lancar = (rekening_lancar / total_rekening * 100) if total_rekening > 0 else 0
else:
    pct_lancar = 0

# Tampilkan KPI Cards dalam 4 kolom
col1, col2, col3, col4 = st.columns(4)

with col1:
    render_kpi_card(
        title="Total Outstanding",
        value=f"Rp {total_outstanding/1_000_000:,.2f} T",
        subtitle="Akumulasi outstanding industri"
    )

with col2:
    render_kpi_card(
        title="Rekening Aktif",
        value=f"{total_rekening/1_000_000:,.2f} Juta",
        subtitle="Jumlah debitur terdaftar"
    )

with col3:
    status_twp = "<span class='badge-low'>Aman</span>" if avg_twp90 <= 2.0 else \
                 ("<span class='badge-med'>Sedang</span>" if avg_twp90 <= 5.0 else "<span class='badge-high'>Bahaya</span>")
    render_kpi_card(
        title="Rata-rata TWP90",
        value=f"{avg_twp90:.2f}%",
        subtitle=f"Status: {status_twp}"
    )

with col4:
    render_kpi_card(
        title="Kolektibilitas Lancar",
        value=f"{pct_lancar:.1f}%",
        subtitle="Debitur dengan pembayaran lancar"
    )

# ─── Baris Visualisasi 1: Analisis Outstanding & Kategori ─────────────────────
st.markdown('<div class="section-title">Ringkasan Portofolio Outstanding & Penerima Dana</div>', unsafe_allow_html=True)
col_left, col_right = st.columns([2, 1])

with col_left:
    # Line chart tren total outstanding per bulan
    tren_df = data["fact_industri"].groupby("bulan")["jumlah_outstanding"].sum().reset_index()
    fig_outstanding = px.line(
        tren_df, 
        x="bulan", 
        y="jumlah_outstanding",
        markers=True,
        title="Tren Total Outstanding Pembiayaan Bulanan (Miliar Rp)",
        labels={"bulan": "Periode", "jumlah_outstanding": "Outstanding (Juta Rp)"},
        color_discrete_sequence=["#1e3a5f"]
    )
    fig_outstanding.update_layout(
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        height=320,
        xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9", tickformat=",.0f"),
        title_font=dict(size=14, color="#1e293b", family="sans-serif")
    )
    fig_outstanding.update_traces(line_width=3, marker=dict(size=8))
    st.plotly_chart(fig_outstanding, use_container_width=True)

with col_right:
    # Pie chart jenis industri
    if not df_industri_filtered.empty:
        industri_df = df_industri_filtered.groupby("nama_jenis_industri")["jumlah_outstanding"].sum().reset_index()
        fig_industri = px.pie(
            industri_df,
            values="jumlah_outstanding",
            names="nama_jenis_industri",
            hole=0.45,
            title="Komposisi Industri Debitur",
            color_discrete_sequence=["#1e3a5f", "#d97706"]
        )
        fig_industri.update_layout(
            template="plotly_white",
            margin=dict(l=20, r=20, t=50, b=20),
            height=320,
            legend=dict(orientation="h", y=-0.1),
            title_font=dict(size=14, color="#1e293b", family="sans-serif")
        )
        st.plotly_chart(fig_industri, use_container_width=True)
    else:
        st.info("Pilih bulan di sidebar untuk menampilkan diagram industri.")

# ─── Baris Visualisasi 2: Peta Risiko & Kerjasama ──────────────────────────────
st.markdown('<div class="section-title">Peta Risiko Wanprestasi & Kerjasama Pemerintah</div>', unsafe_allow_html=True)
col_l2, col_r2 = st.columns([1, 1])

with col_l2:
    # Top 10 wilayah dengan TWP90 tertinggi
    if not df_twp90_filtered.empty:
        twp_top = df_twp90_filtered.groupby("nama_wilayah")["twp90"].mean().reset_index()
        twp_top = twp_top.sort_values("twp90", ascending=False).head(10)
        
        fig_twp = px.bar(
            twp_top,
            x="twp90",
            y="nama_wilayah",
            orientation="h",
            color="twp90",
            title="10 Provinsi dengan Risiko TWP90 Rata-rata Tertinggi (%)",
            labels={"twp90": "TWP90 (%)", "nama_wilayah": "Provinsi"},
            color_continuous_scale=["#16a34a", "#eab308", "#ef4444"]
        )
        fig_twp.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=320,
            yaxis={"categoryorder": "total ascending"},
            coloraxis_showscale=False,
            title_font=dict(size=14, color="#1e293b")
        )
        st.plotly_chart(fig_twp, use_container_width=True)
    else:
        st.info("Tidak ada data TWP90 untuk filter saat ini.")

with col_r2:
    # Tren rekening kerjasama
    if not df_kerjasama_filtered.empty:
        ks_df = df_kerjasama_filtered.groupby(["bulan", "nama_kerjasama"])["jumlah_rekening"].sum().reset_index()
        fig_ks = px.bar(
            ks_df,
            x="bulan",
            y="jumlah_rekening",
            color="nama_kerjasama",
            title="Tren Rekening Berdasarkan Kerjasama Finansial",
            labels={"bulan": "Bulan", "jumlah_rekening": "Jumlah Rekening", "nama_kerjasama": "Kemitraan"},
            barmode="stack",
            color_discrete_sequence=["#1e3a5f", "#cbd5e1"]
        )
        fig_ks.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=320,
            legend=dict(orientation="h", y=-0.15, font=dict(size=9)),
            title_font=dict(size=14, color="#1e293b")
        )
        st.plotly_chart(fig_ks, use_container_width=True)
    else:
        st.info("Tidak ada data kerjasama.")

# ─── Baris 3: Tabel Data Ringkas ───────────────────────────────────────────────
st.markdown('<div class="section-title">Tabel Data Master Outstanding Bulanan</div>', unsafe_allow_html=True)
if not df_industri_filtered.empty:
    tbl_df = df_industri_filtered.groupby(["bulan", "kuartal", "nama_jenis_industri"])["jumlah_outstanding"].sum().reset_index()
    tbl_df = tbl_df.sort_values(["bulan", "jumlah_outstanding"], ascending=[False, False])
    tbl_df.columns = ["Bulan", "Kuartal", "Jenis Industri", "Outstanding (Rp Juta)"]
    
    st.dataframe(
        tbl_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Outstanding (Rp Juta)": st.column_config.NumberColumn(
                format="%,.0f"
            )
        }
    )
else:
    st.warning("Data tidak tersedia untuk ditampilkan.")

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
    <hr style="margin-top: 30px; margin-bottom: 15px; border-color: #cbd5e1;" />
    <div style="display: flex; justify-content: space-between; align-items: center; color: #94a3b8; font-size: 0.8rem;">
        <div>Otoritas Dashboard P2P Lending Indonesia © 2026</div>
        <div>Sistem Informasi Akademik Analisis Bisnis (BI)</div>
    </div>
""", unsafe_allow_html=True)