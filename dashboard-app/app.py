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
from utils import load_all_data_v2, render_sidebar, apply_filters, apply_custom_css, render_kpi_card, init_session_state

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
    init_session_state(data)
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

# ─── Header Dashboard Overview (simple) ───────────────────────────────────────
st.markdown("""
### Dashboard Analisis LPBBTI 2025

Pusat monitoring nasional terintegrasi untuk penyaluran pembiayaan, risiko kredit macet (TWP90), serta profil demografis penerima dana fintech lending Indonesia.
""")

# ─── Perhitungan Metrik Utama (KPI) - Logika Point-in-Time ─────────────────────
# Tentukan bulan terbaru masing-masing data terfilter (karena ada dataset yang tidak lengkap periodenya seperti TWP90)
latest_industri_month = df_industri_filtered["bulan"].max() if not df_industri_filtered.empty else None
latest_gender_month = df_gender_filtered["bulan"].max() if not df_gender_filtered.empty else None
latest_twp90_month = df_twp90_filtered["bulan"].max() if not df_twp90_filtered.empty else None

if latest_industri_month:
    df_industri_latest = df_industri_filtered[df_industri_filtered["bulan"] == latest_industri_month]
    total_outstanding = df_industri_latest["jumlah_outstanding"].sum()
else:
    df_industri_latest = pd.DataFrame()
    total_outstanding = 0

if latest_gender_month:
    df_gender_latest = df_gender_filtered[df_gender_filtered["bulan"] == latest_gender_month]
    total_rekening = df_gender_latest["jumlah_rekening"].sum()
    
    # Hitung rekening lancar
    rekening_lancar = df_gender_latest[df_gender_latest["nama_kualitas"] == "Pendanaan Lancar"]["jumlah_rekening"].sum()
    pct_lancar = (rekening_lancar / total_rekening * 100) if total_rekening > 0 else 0
else:
    df_gender_latest = pd.DataFrame()
    total_rekening = 0
    pct_lancar = 0

if latest_twp90_month:
    df_twp90_latest = df_twp90_filtered[df_twp90_filtered["bulan"] == latest_twp90_month]
    avg_twp90 = df_twp90_latest["twp90"].mean() if not df_twp90_latest.empty else 0
else:
    df_twp90_latest = pd.DataFrame()
    avg_twp90 = 0

# Hapus kategori agregat wilayah yang tidak valid
if not df_twp90_filtered.empty and "nama_wilayah" in df_twp90_filtered.columns:
    df_twp90_filtered = df_twp90_filtered[~df_twp90_filtered["nama_wilayah"].isin(["Jawa", "Luar Jawa"]) ]

# Tampilkan KPI Cards dalam 4 kolom
col1, col2, col3, col4 = st.columns(4)

with col1:
    render_kpi_card(
        title="Total Outstanding",
        value=f"Rp {total_outstanding/1_000_000:,.2f} M",
        subtitle=f"Posisi: {latest_industri_month}" if latest_industri_month else "Tidak ada data"
    )

with col2:
    render_kpi_card(
        title="Rekening Aktif",
        value=f"{total_rekening/1_000_000:,.2f} Jt",
        subtitle=f"Posisi: {latest_gender_month}" if latest_gender_month else "Tidak ada data"
    )

with col3:
    status_twp = "Aman" if avg_twp90 <= 2.0 else ("Sedang" if avg_twp90 <= 5.0 else "Bahaya")
    render_kpi_card(
        title="Rerata TWP90 Wilayah",
        value=f"{avg_twp90:.2f}%",
        subtitle=f"Posisi: {latest_twp90_month} ({status_twp})" if latest_twp90_month else "Tidak ada data"
    )

with col4:
    render_kpi_card(
        title="Kolektibilitas Lancar",
        value=f"{pct_lancar:.1f}%",
        subtitle=f"Posisi: {latest_gender_month}" if latest_gender_month else "Tidak ada data"
    )

# ─── Panel Insight Bisnis Dinamis ──────────────────────────────────────────────
if not latest_industri_month:
    insight_text = "Data untuk periode terpilih belum tersedia. Silakan periksa filter Anda."
else:
    dom_segment = df_industri_latest.groupby("nama_jenis_industri")["jumlah_outstanding"].sum().idxmax() if not df_industri_latest.empty else "Perseorangan"
    insight_text = (
        f"Tren Pertumbuhan Outstanding: Posisi outstanding terakhir pada {latest_industri_month} tercatat sebesar Rp {total_outstanding/1_000_000:,.2f} M. Penyaluran pendanaan ini didominasi oleh segmen {dom_segment}.\n\n"
        f"Kepatuhan Risiko OJK: Rata-rata tingkat wanprestasi 90 hari (TWP90) posisi terbaru ({latest_twp90_month if latest_twp90_month else 'N/A'}) adalah {avg_twp90:.2f}%. Terdapat variasi risiko antar provinsi.\n\n"
        f"Kualitas Portofolio Debitur: Rasio kolektibilitas lancar debitur pada {latest_gender_month} tercatat sebesar {pct_lancar:.1f}%.")

st.markdown("**Analisis Keuangan & Insight Utama**")
st.write(insight_text)

# ─── Baris Visualisasi 1: Analisis Outstanding & Kategori ─────────────────────
st.markdown('### Ringkasan Portofolio Outstanding & Penerima Dana')
col_left, col_right = st.columns([2, 1])

with col_left:
    if not df_industri_filtered.empty:
        # Line chart tren total outstanding per bulan (skala Triliun)
        tren_df = df_industri_filtered.groupby("bulan")["jumlah_outstanding"].sum().reset_index()
        tren_df["jumlah_outstanding_tril"] = tren_df["jumlah_outstanding"] / 1_000_000
        fig_outstanding = px.line(
            tren_df,
            x="bulan",
            y="jumlah_outstanding_tril",
            markers=True,
            title="Tren Total Outstanding Pembiayaan Bulanan (Miliar Rp)",
            labels={"bulan": "Periode", "jumlah_outstanding_tril": "Outstanding (Rp M)"},
            color_discrete_sequence=["#38bdf8"]
        )
        fig_outstanding.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=320,
            xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
            yaxis=dict(showgrid=True, gridcolor="#f1f5f9", tickformat=",.0f"),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        fig_outstanding.update_traces(line_width=3, marker=dict(size=8))
        st.plotly_chart(fig_outstanding, use_container_width=True)
    else:
        st.info("Pilih periode di sidebar untuk menampilkan tren outstanding.")

with col_right:
    # Pie chart jenis industri (menggunakan data terbaru)
    if not df_industri_filtered.empty:
        industri_df = df_industri_latest.groupby("nama_jenis_industri")["jumlah_outstanding"].sum().reset_index()
        industri_df["jumlah_outstanding_tril"] = industri_df["jumlah_outstanding"] / 1_000_000
        fig_industri = px.pie(
            industri_df,
            values="jumlah_outstanding_tril",
            names="nama_jenis_industri",
            hole=0.55,
            title="Komposisi Penerima Outstanding (Miliar Rp)",
            color_discrete_sequence=["#1e3a5f", "#38bdf8"]
        )
        fig_industri.update_layout(
            template="plotly_white",
            margin=dict(l=20, r=20, t=50, b=20),
            height=320,
            legend=dict(orientation="h", y=-0.15),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_industri, use_container_width=True)
    else:
        st.info("Pilih periode di sidebar untuk menampilkan diagram industri.")

# ─── Baris Visualisasi 2: Peta Risiko & Kerjasama ──────────────────────────────
st.markdown('### Peta Risiko Wanprestasi & Kerjasama Pemerintah')
col_l2, col_r2 = st.columns([1, 1])

with col_l2:
    # Top 10 wilayah dengan TWP90 tertinggi (menggunakan data terbaru)
    if not df_twp90_filtered.empty:
        twp_top = df_twp90_latest.groupby("nama_wilayah")["twp90"].mean().reset_index()
        twp_top = twp_top.sort_values("twp90", ascending=False).head(10)
        
        fig_twp = px.bar(
            twp_top,
            x="twp90",
            y="nama_wilayah",
            orientation="h",
            color="twp90",
            title="10 Provinsi dengan Risiko TWP90 Tertinggi (%)",
            labels={"twp90": "TWP90 (%)", "nama_wilayah": "Provinsi"},
            color_continuous_scale=["#10b981", "#fbbf24", "#ef4444"]
        )
        fig_twp.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=320,
            yaxis={"categoryorder": "total ascending"},
            coloraxis_showscale=False,
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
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
            title="Tren Rekening Kemitraan Finansial",
            labels={"bulan": "Bulan", "jumlah_rekening": "Jumlah Rekening", "nama_kerjasama": "Kemitraan"},
            barmode="stack",
            color_discrete_sequence=["#1e3a5f", "#38bdf8"]
        )
        fig_ks.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=320,
            legend=dict(orientation="h", y=-0.2, font=dict(size=9)),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_ks, use_container_width=True)
    else:
        st.info("Tidak ada data kerjasama.")

# ─── Baris 3: Tabel Data Ringkas ───────────────────────────────────────────────
st.markdown('### Tabel Data Master Outstanding Bulanan')
if not df_industri_filtered.empty:
    tbl_df = df_industri_filtered.groupby(["bulan", "kuartal", "nama_jenis_industri"])["jumlah_outstanding"].sum().reset_index()
    tbl_df = tbl_df.sort_values(["bulan", "jumlah_outstanding"], ascending=[False, False])
    tbl_df["Outstanding (Rp M)"] = tbl_df["jumlah_outstanding"] / 1_000_000
    tbl_df = tbl_df.drop(columns=["jumlah_outstanding"]) 
    tbl_df.columns = ["Bulan", "Kuartal", "Jenis Industri", "Outstanding (Rp M)"]
    
    st.dataframe(
        tbl_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Outstanding (Rp M)": st.column_config.NumberColumn(
                format="%,.2f"
            )
        }
    )
else:
    st.warning("Data tidak tersedia untuk ditampilkan.")

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("Otoritas Dashboard P2P Lending Indonesia © 2026 — Sistem Informasi Akademik Analisis Bisnis (BI)")