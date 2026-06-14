"""
=============================================================
 Halaman 2: Analisis Risiko TWP90
 - Monitoring tingkat wanprestasi > 90 hari
 - Klasifikasi level risiko wilayah
 - Perbandingan terhadap batas toleransi OJK (5%)
=============================================================
"""

import os
import sys
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Pastikan folder induk masuk ke sys.path untuk mengimpor utils.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils import load_all_data_v2, render_sidebar, apply_filters, apply_custom_css, render_kpi_card, init_session_state

# ─── Konfigurasi Halaman ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Risiko TWP90 | LPBBTI",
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
# Panggil render_sidebar untuk filter dasar
render_sidebar(data)

# Parameter tambahan spesifik untuk analisis risiko
st.sidebar.markdown("### Batas Ambang Risiko")
risk_thresh = st.sidebar.slider("Batas Risiko Tinggi (%)", 1.0, 5.0, 2.0, 0.1)
med_thresh = st.sidebar.slider("Batas Risiko Sedang (%)", 0.1, 2.0, 0.5, 0.1)
top_n = st.sidebar.slider("Jumlah Wilayah Teratas", 5, 30, 15)

# Terapkan filter ke dataframe
df_twp90_filtered = apply_filters(data["fact_twp90"])

# Tim & Project Info Breadcrumb
st.markdown("""
    <div style="background-color: #f1f5f9; padding: 10px 16px; border-radius: 8px; margin-bottom: 20px; font-size: 0.8rem; color: #475569; border: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
        <div><b>Tugas Besar BI (Milestone 3):</b> Olivia Delisa | Naila Khaira Ahmad | Nabila Nurfatihatul Laila</div>
        <div style="font-weight: 600; color: #0284c7;">Dosen: Ullya Mega Wahyuni, M.Kom</div>
    </div>
""", unsafe_allow_html=True)

def classify_risk(v):
    if v >= risk_thresh:
        return "Tinggi"
    elif v >= med_thresh:
        return "Sedang"
    else:
        return "Rendah"

if not df_twp90_filtered.empty:
    df_twp90_filtered["level_risiko"] = df_twp90_filtered["twp90"].apply(classify_risk)

# ─── Header Halaman ───────────────────────────────────────────────────────────
st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="color: #1e3a5f; font-weight: 800; margin-bottom: 5px;">Analisis Risiko Kredit & TWP90</h1>
        <p style="color: #64748b; font-size: 1.05rem; margin-top: 0;">
            Menyajikan tingkat wanprestasi di atas 90 hari (TWP90) tingkat provinsi serta kepatuhannya terhadap ambang batas OJK.
        </p>
    </div>
""", unsafe_allow_html=True)

# ─── Perhitungan Metrik Risiko ────────────────────────────────────────────────
# ─── Perhitungan Metrik Risiko - Logika Point-in-Time ─────────────────────────
latest_month = df_twp90_filtered["bulan"].max() if not df_twp90_filtered.empty else None

if latest_month:
    df_twp90_latest = df_twp90_filtered[df_twp90_filtered["bulan"] == latest_month]
    avg_twp = df_twp90_latest["twp90"].mean() if not df_twp90_latest.empty else 0
    
    if not df_twp90_latest.empty:
        max_idx = df_twp90_latest["twp90"].idxmax()
        max_twp = df_twp90_latest.loc[max_idx, "twp90"]
        max_wil = df_twp90_latest.loc[max_idx, "nama_wilayah"]
    else:
        max_twp, max_wil = 0, "-"
        
    n_high = df_twp90_latest[df_twp90_latest["level_risiko"] == "Tinggi"]["nama_wilayah"].nunique() if not df_twp90_latest.empty else 0
else:
    avg_twp, max_twp, max_wil, n_high = 0, 0, "-", 0

# Tampilkan KPI Cards
col1, col2, col3, col4 = st.columns(4)
with col1:
    render_kpi_card(
        title="Rerata TWP90 Wilayah",
        value=f"{avg_twp:.2f}%",
        subtitle=f"Posisi: {latest_month}" if latest_month else "Tidak ada data"
    )
with col2:
    render_kpi_card(
        title="TWP90 Status Tertinggi",
        value=f"{max_twp:.2f}%",
        subtitle=f"Provinsi: {max_wil}"
    )
with col3:
    render_kpi_card(
        title="Wilayah Risiko Tinggi",
        value=f"{n_high} Provinsi",
        subtitle=f"Ambang batas ≥ {risk_thresh:.1f}%"
    )
with col4:
    status_ojk = "<span class='badge-low'>Aman</span>" if max_twp <= 5.0 else "<span class='badge-high'>Warning</span>"
    render_kpi_card(
        title="Batas Kepatuhan OJK",
        value="Max 5.00%",
        subtitle=f"Evaluasi tertinggi: {status_ojk}"
    )

st.markdown("")

# ─── Panel Insight Bisnis Dinamis ──────────────────────────────────────────────
wil_over_5 = []
if latest_month and not df_twp90_latest.empty:
    wil_over_5 = df_twp90_latest[df_twp90_latest["twp90"] > 5.0]["nama_wilayah"].tolist()

if not latest_month:
    insight_html = "<li>Data untuk periode terpilih belum tersedia. Silakan periksa filter Anda.</li>"
else:
    list_wil = ", ".join(wil_over_5) if wil_over_5 else "Tidak ada (Semua wilayah patuh/aman)"
    insight_html = f"""
    <li><b>Rerata Risiko Wilayah:</b> Rata-rata TWP90 berada di angka <b>{avg_twp:.2f}%</b> pada periode <b>{latest_month}</b>. Secara umum, industri pembiayaan P2P Lending masih terkendali, namun kewaspadaan perlu ditingkatkan untuk wilayah tertentu.</li>
    <li><b>Pelanggaran Batas OJK:</b> Terdapat <b>{len(wil_over_5)} provinsi</b> yang melampaui batas aman 5.0% dari OJK. Provinsi-provinsi tersebut adalah: <b>{list_wil}</b>. Wilayah ini memerlukan pemantauan ketat dan pengetatan kriteria penyaluran pinjaman.</li>
    <li><b>Konsentrasi Kerawanan Terbesar:</b> Tingkat risiko tertinggi tercatat di provinsi <b>{max_wil}</b> dengan nilai TWP90 mencapai <b>{max_twp:.2f}%</b>. Hal ini menunjukkan kerawanan kredit yang tinggi di area tersebut yang bisa disebabkan oleh faktor ekonomi lokal atau kegagalan sektor industri dominan setempat.</li>
    """

st.markdown(f"""
    <div class="insight-card">
        <div class="insight-header">
            <span>\U0001F4A1</span> <b>Analisis Risiko & Insight Utama ({st.session_state.get("filter_type", "Bulanan")})</b>
        </div>
        <div class="insight-body">
            <ul>
                {insight_html}
            </ul>
        </div>
    </div>
""", unsafe_allow_html=True)

# ─── Baris 1: Bar Chart per Wilayah ───────────────────────────────────────────
st.markdown('<div class="section-title">Tingkat TWP90 Rata-rata per Provinsi</div>', unsafe_allow_html=True)
if not df_twp90_filtered.empty:
    agg_wil = df_twp90_filtered.groupby("nama_wilayah")["twp90"].mean().reset_index()
    agg_wil = agg_wil.sort_values("twp90", ascending=False).head(top_n)
    agg_wil["level_risiko"] = agg_wil["twp90"].apply(classify_risk)
    
    color_map = {"Tinggi": "#ef4444", "Sedang": "#f59e0b", "Rendah": "#10b981"}
    
    fig_bar = px.bar(
        agg_wil,
        x="twp90",
        y="nama_wilayah",
        orientation="h",
        color="level_risiko",
        color_discrete_map=color_map,
        title=f"Rerata TWP90 per Wilayah (Top {top_n} Provinsi)",
        labels={"twp90": "Rata-rata TWP90 (%)", "nama_wilayah": "Provinsi", "level_risiko": "Klasifikasi Risiko"},
        text="twp90"
    )
    fig_bar.update_traces(
        texttemplate="%{text:.2f}%",
        textposition="outside",
        cliponaxis=False
    )
    fig_bar.update_layout(
        template="plotly_white",
        margin=dict(l=40, r=40, t=50, b=40),
        height=max(350, top_n * 24),
        yaxis={"categoryorder": "total ascending"},
        xaxis_title="TWP90 (%)",
        legend=dict(orientation="h", y=1.05),
        title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
    )
    st.plotly_chart(fig_bar, use_container_width=True)
else:
    st.info("Pilih filter di sidebar.")

# ─── Baris 2: Tren TWP90 & Distribusi Risiko ────────────────────────────────────
st.markdown('<div class="section-title">Tren Risiko Nasional & Distribusi Wilayah</div>', unsafe_allow_html=True)
col_l, col_r = st.columns([2, 1])

with col_l:
    if not df_twp90_filtered.empty:
        # Tren nasional bulanan
        tren_twp = df_twp90_filtered.groupby("bulan")["twp90"].mean().reset_index()
        
        fig_tren = go.Figure()
        fig_tren.add_trace(go.Scatter(
            x=tren_twp["bulan"],
            y=tren_twp["twp90"],
            mode="lines+markers",
            name="Rerata TWP90",
            line=dict(color="#ef4444", width=3),
            marker=dict(size=8, symbol="circle")
        ))
        
        # Garis OJK 5%
        fig_tren.add_hline(
            y=5.0,
            line_dash="dash",
            line_color="#7c3aed",
            annotation_text="Batas Aman OJK (5%)",
            annotation_position="top right"
        )
        
        # Garis batas tinggi
        fig_tren.add_hline(
            y=risk_thresh,
            line_dash="dot",
            line_color="#f59e0b",
            annotation_text=f"Batas Risiko Tinggi ({risk_thresh}%)",
            annotation_position="bottom left"
        )
        
        fig_tren.update_layout(
            template="plotly_white",
            title="Tren TWP90 Rata-rata Nasional per Bulan",
            xaxis_title="Bulan",
            yaxis_title="TWP90 (%)",
            height=320,
            margin=dict(l=40, r=40, t=50, b=40),
            xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
            yaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_tren, use_container_width=True)

with col_r:
    if not df_twp90_filtered.empty:
        # Pie chart distribusi level risiko
        risk_dist = df_twp90_latest.groupby("level_risiko")["nama_wilayah"].nunique().reset_index() if latest_month else pd.DataFrame()
        if not risk_dist.empty:
            risk_dist.columns = ["Level Risiko", "Jumlah Provinsi"]
            
            fig_pie = px.pie(
                risk_dist,
                values="Jumlah Provinsi",
                names="Level Risiko",
                color="Level Risiko",
                color_discrete_map=color_map,
                hole=0.55,
                title="Pembagian Provinsi per Level Risiko"
            )
            fig_pie.update_layout(
                template="plotly_white",
                margin=dict(l=20, r=20, t=50, b=20),
                height=320,
                legend=dict(orientation="h", y=-0.1),
                title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
            )
            st.plotly_chart(fig_pie, use_container_width=True)

# ─── Baris 3: Heatmap Risiko Provinsi ──────────────────────────────────────────
st.markdown('<div class="section-title">Heatmap Kepadatan TWP90 - Periode vs Provinsi (Top 15 Teratas)</div>', unsafe_allow_html=True)
if not df_twp90_filtered.empty:
    top15_wil = df_twp90_filtered.groupby("nama_wilayah")["twp90"].mean().nlargest(15).index.tolist()
    heat_df = df_twp90_filtered[df_twp90_filtered["nama_wilayah"].isin(top15_wil)]
    
    if not heat_df.empty:
        # Pivot data untuk heatmap
        pivot_heat = heat_df.pivot_table(
            index="nama_wilayah",
            columns="bulan",
            values="twp90",
            aggfunc="mean"
        )
        
        fig_heat = px.imshow(
            pivot_heat,
            color_continuous_scale=["#10b981", "#fbbf24", "#ef4444"],
            title="Matriks Risiko TWP90 per Bulan per Wilayah (%)",
            labels=dict(x="Bulan", y="Wilayah", color="TWP90 (%)"),
            aspect="auto"
        )
        fig_heat.update_layout(
            template="plotly_white",
            height=400,
            margin=dict(l=40, r=40, t=50, b=40),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_heat, use_container_width=True)

# ─── Tabel Detail Risiko ──────────────────────────────────────────────────────
st.markdown('<div class="section-title">Tabel Klasifikasi Risiko Berdasarkan Wilayah</div>', unsafe_allow_html=True)
if not df_twp90_filtered.empty:
    tbl_risk = df_twp90_filtered.groupby("nama_wilayah").agg(
        twp_min=("twp90", "min"),
        twp_max=("twp90", "max"),
        twp_avg=("twp90", "mean")
    ).reset_index()
    
    tbl_risk["level_risiko"] = tbl_risk["twp_avg"].apply(classify_risk)
    tbl_risk = tbl_risk.sort_values("twp_avg", ascending=False)
    tbl_risk.columns = ["Provinsi", "TWP90 Min (%)", "TWP90 Max (%)", "TWP90 Rata-rata (%)", "Status Risiko"]
    
    st.dataframe(
        tbl_risk,
        use_container_width=True,
        hide_index=True,
        column_config={
            "TWP90 Min (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "TWP90 Max (%)": st.column_config.NumberColumn(format="%.2f%%"),
            "TWP90 Rata-rata (%)": st.column_config.NumberColumn(format="%.2f%%")
        }
    )

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
    <hr style="margin-top: 30px; margin-bottom: 15px; border-color: #cbd5e1;" />
    <div style="text-align: center; color: #94a3b8; font-size: 0.8rem;">
        Dashboard LPBBTI P2P Lending 2025 | Modul Pengawasan Risiko OJK
    </div>
""", unsafe_allow_html=True)
