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
from utils import load_all_data_v2, render_sidebar, apply_filters, apply_custom_css, render_kpi_card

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
except Exception as e:
    st.error(f"Gagal memuat data: {e}")
    st.stop()

# ─── Render Sidebar & Filter ──────────────────────────────────────────────────
render_sidebar(data)

# Terapkan filter ke dataframe relevan
df_pemberi_filtered = apply_filters(data["fact_pemberi"])
df_industri_filtered = apply_filters(data["fact_industri"])

# ─── Header Halaman ───────────────────────────────────────────────────────────
st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="color: #1e3a5f; font-weight: 800; margin-bottom: 5px;">Analisis Portofolio Outstanding</h1>
        <p style="color: #64748b; font-size: 1.05rem; margin-top: 0;">
            Menelusuri penyaluran pembiayaan berdasarkan kategori pemberi dana, kewarganegaraan, dan segmen industri penerima.
        </p>
    </div>
""", unsafe_allow_html=True)

# ─── Perhitungan Metrik ────────────────────────────────────────────────────────
total_outstanding = df_pemberi_filtered["jumlah_outstanding"].sum() if not df_pemberi_filtered.empty else 0

if not df_pemberi_filtered.empty:
    dn = df_pemberi_filtered[df_pemberi_filtered["kewarganegaraan"] == "Dalam Negeri"]["jumlah_outstanding"].sum()
    ln = df_pemberi_filtered[df_pemberi_filtered["kewarganegaraan"] == "Luar Negeri"]["jumlah_outstanding"].sum()
    persen_dn = (dn / total_outstanding * 100) if total_outstanding > 0 else 0
else:
    dn, ln, persen_dn = 0, 0, 0

# Tampilkan KPI Cards
col1, col2, col3 = st.columns(3)
with col1:
    render_kpi_card(
        title="Total Outstanding",
        value=f"Rp {total_outstanding/1_000_000:,.2f} T",
        subtitle="Dari seluruh tipe pendanaan"
    )
with col2:
    render_kpi_card(
        title="Lender Dalam Negeri",
        value=f"Rp {dn/1_000_000:,.2f} T",
        subtitle=f"Kontribusi: {persen_dn:.1f}% dari total"
    )
with col3:
    render_kpi_card(
        title="Lender Luar Negeri",
        value=f"Rp {ln/1_000_000:,.2f} T",
        subtitle=f"Kontribusi: {100 - persen_dn:.1f}% dari total"
    )

st.markdown("")

# ─── Baris 1: Tren per Kategori Pemberi ─────────────────────────────────────────
st.markdown('<div class="section-title">Tren Outstanding per Kategori Pemberi Dana</div>', unsafe_allow_html=True)
if not df_pemberi_filtered.empty:
    tren_pemberi = df_pemberi_filtered.groupby(["bulan", "nama_kategori_pemberi"])["jumlah_outstanding"].sum().reset_index()
    
    fig_line = px.line(
        tren_pemberi,
        x="bulan",
        y="jumlah_outstanding",
        color="nama_kategori_pemberi",
        markers=True,
        title="Outstanding Bulanan per Kategori Pemberi (Juta Rp)",
        labels={"bulan": "Bulan", "jumlah_outstanding": "Outstanding (Rp Juta)", "nama_kategori_pemberi": "Kategori"},
        color_discrete_sequence=px.colors.qualitative.Prism
    )
    fig_line.update_layout(
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        height=380,
        legend=dict(orientation="h", y=-0.15, font=dict(size=9)),
        xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9", tickformat=",.0f")
    )
    fig_line.update_traces(line_width=3, marker=dict(size=6))
    st.plotly_chart(fig_line, use_container_width=True)
else:
    st.info("Pilih data bulan di sidebar.")

# ─── Baris 2: Komposisi Perbandingan & Proporsi ─────────────────────────────────
st.markdown('<div class="section-title">Analisis Komposisi Kewarganegaraan Lender</div>', unsafe_allow_html=True)
col_a, col_b = st.columns([3, 2])

with col_a:
    if not df_pemberi_filtered.empty:
        # Bar chart grouped
        bar_kat = df_pemberi_filtered.groupby(["nama_kategori_pemberi", "kewarganegaraan"])["jumlah_outstanding"].sum().reset_index()
        bar_kat = bar_kat.sort_values("jumlah_outstanding", ascending=False)
        
        fig_bar = px.bar(
            bar_kat,
            x="nama_kategori_pemberi",
            y="jumlah_outstanding",
            color="kewarganegaraan",
            barmode="group",
            title="Total Outstanding per Tipe Lembaga / Kategori",
            labels={"nama_kategori_pemberi": "Kategori Pemberi", "jumlah_outstanding": "Outstanding (Rp Juta)", "kewarganegaraan": "Kewarganegaraan"},
            color_discrete_map={"Dalam Negeri": "#1e3a5f", "Luar Negeri": "#d97706"}
        )
        fig_bar.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=360,
            xaxis_tickangle=-15,
            legend=dict(orientation="h", y=1.05)
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("Belum ada data.")

with col_b:
    if not df_pemberi_filtered.empty:
        # Pie chart proporsi
        pie_kewarga = df_pemberi_filtered.groupby("kewarganegaraan")["jumlah_outstanding"].sum().reset_index()
        fig_pie = px.pie(
            pie_kewarga,
            values="jumlah_outstanding",
            names="kewarganegaraan",
            hole=0.5,
            title="Proporsi Outstanding: Domestik vs Asing",
            color_discrete_map={"Dalam Negeri": "#1e3a5f", "Luar Negeri": "#d97706"}
        )
        fig_pie.update_layout(
            template="plotly_white",
            margin=dict(l=20, r=20, t=50, b=20),
            height=360,
            legend=dict(orientation="h", y=-0.1)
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
        color_discrete_map={"Perseorangan": "#1e3a5f", "Badan Usaha": "#d97706"}
    )
    fig_area.update_layout(
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        height=320,
        legend=dict(orientation="h", y=1.05),
        xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
        yaxis=dict(showgrid=True, gridcolor="#f1f5f9", tickformat=",.0f")
    )
    st.plotly_chart(fig_area, use_container_width=True)

# ─── Tabel Detail Data ─────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Tabel Rincian Data Outstanding per Kategori</div>', unsafe_allow_html=True)
if not df_pemberi_filtered.empty:
    tbl = df_pemberi_filtered.groupby(["bulan", "kewarganegaraan", "nama_kategori_pemberi"])["jumlah_outstanding"].sum().reset_index()
    tbl = tbl.sort_values(["bulan", "jumlah_outstanding"], ascending=[True, False])
    tbl.columns = ["Bulan", "Kewarganegaraan", "Kategori Pemberi", "Outstanding (Rp Juta)"]
    
    st.dataframe(
        tbl,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Outstanding (Rp Juta)": st.column_config.NumberColumn(format="%,.0f")
        }
    )

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
    <hr style="margin-top: 30px; margin-bottom: 15px; border-color: #cbd5e1;" />
    <div style="text-align: center; color: #94a3b8; font-size: 0.8rem;">
        Dashboard LPBBTI P2P Lending 2025 | Modul Outstanding Analisis
    </div>
""", unsafe_allow_html=True)
