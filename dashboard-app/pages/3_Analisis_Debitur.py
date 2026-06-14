"""
=============================================================
 Halaman 3: Analisis Demografi Debitur (Borrowers Profile)
 - Profiling berdasarkan jenis kelamin (Gender)
 - Profiling berdasarkan kelompok usia (Age Group)
 - Analisis kolektibilitas / kualitas pendanaan per demografi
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
    page_title="Demografi Debitur | LPBBTI",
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
df_gender_filtered = apply_filters(data["fact_gender"])
df_usia_filtered = apply_filters(data["fact_usia"])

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
        <h1 style="color: #0f172a; font-weight: 850; margin-bottom: 5px; letter-spacing: -0.02em;">Analisis Demografi Debitur</h1>
        <p style="color: #64748b; font-size: 1.05rem; margin-top: 0; font-weight: 500;">
            Mengidentifikasi sebaran debitur berdasarkan segmen jenis kelamin dan kelompok umur untuk mengukur kualitas pengembalian dana.
        </p>
    </div>
""", unsafe_allow_html=True)

# ─── Perhitungan Metrik - Logika Point-in-Time ─────────────────────────────────
latest_month = df_gender_filtered["bulan"].max() if not df_gender_filtered.empty else None

if latest_month:
    df_gender_latest = df_gender_filtered[df_gender_filtered["bulan"] == latest_month]
    df_usia_latest = df_usia_filtered[df_usia_filtered["bulan"] == latest_month] if not df_usia_filtered.empty else pd.DataFrame()
    
    total_rekening = df_gender_latest["jumlah_rekening"].sum()
    rekening_laki = df_gender_latest[df_gender_latest["nama_gender"] == "Laki-laki"]["jumlah_rekening"].sum()
    rekening_perempuan = df_gender_latest[df_gender_latest["nama_gender"] == "Perempuan"]["jumlah_rekening"].sum()
    pct_perempuan = (rekening_perempuan / total_rekening * 100) if total_rekening > 0 else 0
    
    if not df_usia_latest.empty:
        top_usia_df = df_usia_latest.groupby("nama_usia")["jumlah_rekening"].sum().reset_index()
        top_usia_row = top_usia_df.loc[top_usia_df["jumlah_rekening"].idxmax()] if len(top_usia_df) > 0 else None
        top_usia_name = top_usia_row["nama_usia"] if top_usia_row is not None else "-"
        top_usia_val = top_usia_row["jumlah_rekening"] if top_usia_row is not None else 0
        pct_top_usia = (top_usia_val / total_rekening * 100) if total_rekening > 0 else 0
    else:
        top_usia_name, pct_top_usia = "-", 0
else:
    total_rekening, rekening_laki, rekening_perempuan, pct_perempuan, top_usia_name, pct_top_usia = 0, 0, 0, 0, "-", 0

# Tampilkan KPI Cards
col1, col2, col3, col4 = st.columns(4)
with col1:
    render_kpi_card(
        title="Total Akun Rekening",
        value=f"{total_rekening/1_000_000:,.2f} Jt",
        subtitle=f"Posisi: {latest_month}" if latest_month else "Tidak ada data"
    )
with col2:
    render_kpi_card(
        title="Debitur Laki-laki",
        value=f"{rekening_laki/1_000_000:,.2f} Jt",
        subtitle=f"Proporsi: {100 - pct_perempuan:.1f}%"
    )
with col3:
    render_kpi_card(
        title="Debitur Perempuan",
        value=f"{rekening_perempuan/1_000_000:,.2f} Jt",
        subtitle=f"Proporsi: {pct_perempuan:.1f}%"
    )
with col4:
    render_kpi_card(
        title="Kelompok Usia Dominan",
        value=top_usia_name,
        subtitle=f"Menguasai {pct_top_usia:.1f}% pasar"
    )

st.markdown("")

# ─── Panel Insight Bisnis Dinamis ──────────────────────────────────────────────
npl_gender_info = ""
npl_usia_info = ""
if latest_month:
    df_g_non_lancar = df_gender_latest[df_gender_latest["nama_kualitas"] != "Pendanaan Lancar"]
    g_npl = df_g_non_lancar.groupby("nama_gender")["jumlah_rekening"].sum()
    g_tot = df_gender_latest.groupby("nama_gender")["jumlah_rekening"].sum()
    g_npl_pct = (g_npl / g_tot * 100).fillna(0)
    
    gender_highest_npl = g_npl_pct.idxmax() if len(g_npl_pct) > 0 else "-"
    val_gender_npl = g_npl_pct.max() if len(g_npl_pct) > 0 else 0
    
    npl_gender_info = f"Debitur <b>{gender_highest_npl}</b> memiliki tingkat risiko non-lancar yang sedikit lebih tinggi yaitu sebesar <b>{val_gender_npl:.2f}%</b> dari total akun gendernya."
    
    if not df_usia_latest.empty:
        df_u_non_lancar = df_usia_latest[df_usia_latest["nama_kualitas"] != "Pendanaan Lancar"]
        u_npl = df_u_non_lancar.groupby("nama_usia")["jumlah_rekening"].sum()
        u_tot = df_usia_latest.groupby("nama_usia")["jumlah_rekening"].sum()
        u_npl_pct = (u_npl / u_tot * 100).fillna(0)
        
        usia_highest_npl = u_npl_pct.idxmax() if len(u_npl_pct) > 0 else "-"
        val_usia_npl = u_npl_pct.max() if len(u_npl_pct) > 0 else 0
        
        npl_usia_info = f"Sedangkan untuk kelompok umur, rasio gagal bayar tertinggi terkonsentrasi pada usia <b>{usia_highest_npl}</b> dengan rasio sebesar <b>{val_usia_npl:.2f}%</b>."

# ─── Panel Insight Bisnis Dinamis ──────────────────────────────────────────────
if not latest_month:
    insight_html = "<li>Data untuk periode terpilih belum tersedia. Silakan periksa filter Anda.</li>"
else:
    insight_html = f"""
    <li><b>Pangsa Pasar Usia Produktif:</b> Segmen debitur didominasi secara signifikan oleh kelompok usia <b>{top_usia_name}</b> yang mencakup <b>{pct_top_usia:.1f}%</b> dari total rekening aktif. Hal ini menunjukkan adaptasi teknologi keuangan yang sangat tinggi pada kelompok usia muda/produktif.</li>
    <li><b>Kualitas Kredit per Gender:</b> {npl_gender_info} Hal ini mengindikasikan pentingnya strategi penilaian kredit berbasis karakteristik perilaku debitur per gender.</li>
    <li><b>Kualitas Kredit per Kelompok Usia:</b> {npl_usia_info} Kelompok ini biasanya membutuhkan edukasi finansial yang lebih intensif atau pengetatan limit kredit guna mengendalikan laju gagal bayar.</li>
    """

st.markdown(f"""
    <div class="insight-card">
        <div class="insight-header">
            <span>\U0001F4A1</span> <b>Analisis Demografi & Insight Utama ({st.session_state.get("filter_type", "Bulanan")})</b>
        </div>
        <div class="insight-body">
            <ul>
                {insight_html}
            </ul>
        </div>
    </div>
""", unsafe_allow_html=True)

# ─── Baris 1: Analisis Berdasarkan Gender ─────────────────────────────────────
st.markdown('<div class="section-title">Analisis Kualitas Pembiayaan Berdasarkan Gender</div>', unsafe_allow_html=True)
col_gl, col_gr = st.columns([3, 2])

# Urutan Kualitas Pembiayaan standar OJK
order_kual = [
    "Pendanaan Lancar", 
    "Pendanaan Dalam Perhatian Khusus", 
    "Pendanaan Kurang Lancar", 
    "Pendanaan Diragukan", 
    "Pendanaan Macet"
]
color_kual_map = {
    "Pendanaan Lancar": "#10b981", 
    "Pendanaan Dalam Perhatian Khusus": "#fbbf24", 
    "Pendanaan Kurang Lancar": "#f59e0b", 
    "Pendanaan Diragukan": "#ef4444", 
    "Pendanaan Macet": "#b91c1c"
}

with col_gl:
    if not df_gender_filtered.empty:
        # Stacked bar kualitas per gender (menggunakan data terbaru)
        gender_kual = df_gender_latest.groupby(["nama_gender", "nama_kualitas"])["jumlah_rekening"].sum().reset_index()
        fig_gender = px.bar(
            gender_kual,
            x="nama_gender",
            y="jumlah_rekening",
            color="nama_kualitas",
            title="Kualitas Penyaluran Pembiayaan per Gender (Jumlah Rekening)",
            labels={"nama_gender": "Jenis Kelamin", "jumlah_rekening": "Jumlah Rekening", "nama_kualitas": "Kolektibilitas"},
            category_orders={"nama_kualitas": order_kual},
            color_discrete_map=color_kual_map
        )
        fig_gender.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=340,
            legend=dict(orientation="h", y=-0.15, font=dict(size=9)),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_gender, use_container_width=True)
    else:
        st.info("Pilih filter di sidebar.")

with col_gr:
    if not df_gender_filtered.empty:
        # Pie gender distribution (menggunakan data terbaru)
        gender_dist = df_gender_latest.groupby("nama_gender")["jumlah_rekening"].sum().reset_index()
        fig_g_pie = px.pie(
            gender_dist,
            values="jumlah_rekening",
            names="nama_gender",
            hole=0.55,
            title="Pembagian Pangsa Pasar Gender",
            color_discrete_sequence=["#1e3a5f", "#38bdf8"]
        )
        fig_g_pie.update_layout(
            template="plotly_white",
            margin=dict(l=20, r=20, t=50, b=20),
            height=340,
            legend=dict(orientation="h", y=-0.1),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_g_pie, use_container_width=True)

# ─── Baris 2: Analisis Berdasarkan Kelompok Usia ────────────────────────────────
st.markdown('<div class="section-title">Analisis Kualitas Pembiayaan Berdasarkan Usia</div>', unsafe_allow_html=True)
col_ul, col_ur = st.columns([3, 2])

with col_ul:
    if not df_usia_filtered.empty:
        # Stacked bar kualitas per kelompok usia (menggunakan data terbaru)
        usia_kual = df_usia_latest.groupby(["nama_usia", "nama_kualitas"])["jumlah_rekening"].sum().reset_index()
        fig_usia = px.bar(
            usia_kual,
            x="nama_usia",
            y="jumlah_rekening",
            color="nama_kualitas",
            title="Kualitas Pembiayaan Berdasarkan Kelompok Umur (Jumlah Rekening)",
            labels={"nama_usia": "Kelompok Usia", "jumlah_rekening": "Jumlah Rekening", "nama_kualitas": "Kolektibilitas"},
            category_orders={"nama_kualitas": order_kual, "nama_usia": ["≤19 Tahun", "19–34 Tahun", "35–54 Tahun", ">54 Tahun"]},
            color_discrete_map=color_kual_map
        )
        fig_usia.update_layout(
            template="plotly_white",
            margin=dict(l=40, r=40, t=50, b=40),
            height=340,
            legend=dict(orientation="h", y=-0.15, font=dict(size=9)),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_usia, use_container_width=True)

with col_ur:
    if not df_usia_filtered.empty:
        # Pie usia distribution (menggunakan data terbaru)
        usia_dist = df_usia_latest.groupby("nama_usia")["jumlah_rekening"].sum().reset_index()
        fig_u_pie = px.pie(
            usia_dist,
            values="jumlah_rekening",
            names="nama_usia",
            hole=0.55,
            title="Komposisi Debitur Berdasarkan Usia",
            category_orders={"nama_usia": ["≤19 Tahun", "19–34 Tahun", "35–54 Tahun", ">54 Tahun"]},
            color_discrete_sequence=["#cbd5e1", "#1e3a5f", "#38bdf8", "#475569"]
        )
        fig_u_pie.update_layout(
            template="plotly_white",
            margin=dict(l=20, r=20, t=50, b=20),
            height=340,
            legend=dict(orientation="h", y=-0.1),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_u_pie, use_container_width=True)

# ─── Tabel Data Ringkasan Demografi ─────────────────────────────────────────────
st.markdown('<div class="section-title">Tabel Detail Kualitas Rekening per Segmen Demografi</div>', unsafe_allow_html=True)
if not df_gender_filtered.empty and not df_usia_filtered.empty:
    tab1, tab2 = st.tabs(["Sebaran Kualitas per Gender", "Sebaran Kualitas per Kelompok Usia"])
    
    with tab1:
        tbl_g = df_gender_filtered.groupby(["bulan", "nama_gender", "nama_kualitas"])["jumlah_rekening"].sum().reset_index()
        tbl_g = tbl_g.sort_values(["bulan", "nama_gender", "jumlah_rekening"], ascending=[True, True, False])
        tbl_g.columns = ["Bulan", "Gender", "Kolektibilitas Kualitas", "Jumlah Rekening"]
        st.dataframe(
            tbl_g,
            use_container_width=True,
            hide_index=True,
            column_config={"Jumlah Rekening": st.column_config.NumberColumn(format="%,.0f")}
        )
        
    with tab2:
        tbl_u = df_usia_filtered.groupby(["bulan", "nama_usia", "nama_kualitas"])["jumlah_rekening"].sum().reset_index()
        tbl_u = tbl_u.sort_values(["bulan", "nama_usia", "jumlah_rekening"], ascending=[True, True, False])
        tbl_u.columns = ["Bulan", "Kelompok Usia", "Kolektibilitas Kualitas", "Jumlah Rekening"]
        st.dataframe(
            tbl_u,
            use_container_width=True,
            hide_index=True,
            column_config={"Jumlah Rekening": st.column_config.NumberColumn(format="%,.0f")}
        )

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
    <hr style="margin-top: 30px; margin-bottom: 15px; border-color: #cbd5e1;" />
    <div style="text-align: center; color: #94a3b8; font-size: 0.8rem;">
        Dashboard LPBBTI P2P Lending 2026 | Modul Profiling & Demografi Debitur
    </div>
""", unsafe_allow_html=True)
