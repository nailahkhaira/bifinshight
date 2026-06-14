"""
=============================================================
 Halaman 4: Analisis Prediksi & Klaster (Geografis & ML)
 - Peta Sebaran Risiko Geografis Indonesia
 - Prediksi Tren Outstanding & TWP90 Nasional
 - Klasterisasi Wilayah Berdasarkan Tingkat Risiko
=============================================================
"""

import os
import sys
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Pastikan folder induk masuk ke sys.path untuk mengimpor utils.py
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils import load_all_data_v2, render_sidebar, apply_filters, apply_custom_css, render_kpi_card, init_session_state

# ─── Konfigurasi Halaman ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Prediksi & Klaster | LPBBTI",
    layout="wide"
)

# Terapkan CSS kustom
apply_custom_css()

# Koordinat Geografis Provinsi Indonesia
PROVINCE_COORDS = {
    "Banten": (-6.4058, 106.0600),
    "DKI Jakarta": (-6.2088, 106.8456),
    "Jawa Barat": (-7.0909, 107.6689),
    "Jawa Tengah": (-7.1509, 110.1402),
    "DI Yogyakarta": (-7.8753, 110.4262),
    "Jawa Timur": (-7.5360, 112.2331),
    "Nangroe Aceh Darussalam": (4.6951, 96.7494),
    "Sumatera Utara": (2.1153, 99.5450),
    "Sumatera Barat": (-0.7399, 100.8000),
    "Riau": (0.2933, 101.7068),
    "Kepulauan Riau": (3.9456, 108.1428),
    "Kepulauan Bangka Belitung": (-2.7410, 106.4406),
    "Jambi": (-1.6101, 102.7758),
    "Sumatera Selatan": (-3.3194, 104.9142),
    "Bengkulu": (-3.5778, 102.3463),
    "Lampung": (-4.5586, 105.4000),
    "Kalimantan Barat": (-0.2789, 111.4753),
    "Kalimantan Tengah": (-1.6814, 113.3823),
    "Kalimantan Utara": (3.0731, 116.0413),
    "Kalimantan Timur": (0.5386, 116.4194),
    "Kalimantan Selatan": (-3.0926, 115.2838),
    "Sulawesi Utara": (0.6246, 123.9750),
    "Gorontalo": (0.6999, 122.4467),
    "Sulawesi Tengah": (-1.4300, 121.4456),
    "Sulawesi Barat": (-2.8441, 119.2321),
    "Sulawesi Selatan": (-3.6687, 119.9740),
    "Sulawesi Tenggara": (-4.1449, 122.1746),
    "Bali": (-8.4095, 115.1889),
    "Nusa Tenggara Barat": (-8.6529, 117.3616),
    "Nusa Tenggara Timur": (-8.6573, 121.0794),
    "Maluku Utara": (1.4859, 127.8087),
    "Maluku": (-3.2384, 130.1453),
    "Papua Barat": (-1.3361, 132.5714),
    "Papua": (-4.2699, 138.0803),
    "Papua Tengah": (-3.9000, 136.5000),
    "Papua Pegunungan": (-4.0000, 139.5000),
    "Papua Selatan": (-7.5000, 140.0000),
    "Papua Barat Daya": (-1.1000, 131.5000),
    "Jawa": (-7.3000, 109.8000),
    "Luar Jawa": (-2.0000, 115.0000),
}

# ─── Muat Data ────────────────────────────────────────────────────────────────
try:
    data = load_all_data_v2()
    init_session_state(data)
except Exception as e:
    st.error(f"Gagal memuat data: {e}")
    st.stop()

# ─── Render Sidebar & Filter ──────────────────────────────────────────────────
render_sidebar(data)

# Terapkan filter ke data TWP90
df_twp90_filtered = apply_filters(data["fact_twp90"])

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
        <h1 style="color: #0f172a; font-weight: 850; margin-bottom: 5px; letter-spacing: -0.02em;">Prediksi dan Klasterisasi Risiko</h1>
        <p style="color: #64748b; font-size: 1.05rem; margin-top: 0; font-weight: 500;">
            Pemodelan prediktif tren kredit nasional, pengelompokan wilayah berdasarkan indikator risiko, dan visualisasi pemetaan geografis Indonesia.
        </p>
    </div>
""", unsafe_allow_html=True)

# ─── PETA SEBARAN GEOGRAFIS INDONESIA ──────────────────────────────────────────
# ─── PRE-CALCULATIONS (FORECASTING & CLUSTERING) FOR INSIGHTS ──────────────────
# 1. Forecasting Calculations
hist_industri = data["fact_industri"].groupby("bulan")["jumlah_outstanding"].sum().reset_index().sort_values("bulan")
hist_twp = data["fact_twp90"].groupby("bulan")["twp90"].mean().reset_index().sort_values("bulan")

def generate_forecast(df, val_col):
    """Fungsi pembantu membuat prediksi bulan ke depan menggunakan regresi linear."""
    y = df[val_col].values
    x = np.arange(len(y))
    
    # Fit linear regression
    slope, intercept = np.polyfit(x, y, 1)
    
    # Tentukan string bulan berikutnya
    last_bulan = df["bulan"].iloc[-1]
    y_str, m_str = map(int, last_bulan.split("-"))
    next_m = m_str + 1
    next_y = y_str
    if next_m > 12:
        next_m = 1
        next_y += 1
    next_bulan = f"{next_y}-{next_m:02d}"
    
    # Prediksi
    pred_val = slope * len(y) + intercept
    pred_val = max(0, pred_val) # Cegah nilai negatif
    
    # Siapkan dataframes untuk visualisasi
    past_df = pd.DataFrame({
        "Bulan": df["bulan"],
        "Nilai": y,
        "Kategori": "Historis"
    })
    pred_df = pd.DataFrame({
        "Bulan": [next_bulan],
        "Nilai": [pred_val],
        "Kategori": "Prediksi"
    })
    
    return past_df, pred_df, next_bulan, pred_val

if not hist_industri.empty:
    past_out, pred_out, next_b, val_pred = generate_forecast(hist_industri, "jumlah_outstanding")
    out_trend_dir = "MENINGKAT 📈" if (val_pred > past_out['Nilai'].iloc[-1]) else "MENURUN 📉"
else:
    val_pred, next_b, out_trend_dir = 0, "-", "-"

if not hist_twp.empty:
    past_twp, pred_twp, next_b_twp, val_pred_twp = generate_forecast(hist_twp, "twp90")
    twp_trend_dir = "MENINGKAT ⚠️" if (val_pred_twp > past_twp['Nilai'].iloc[-1]) else "MENURUN ✅"
else:
    val_pred_twp, next_b_twp, twp_trend_dir = 0, "-", "-"

# 2. Clustering Calculations
def run_custom_kmeans(df, features, k=3):
    X = df[features].values.copy()
    mean = np.mean(X, axis=0)
    std = np.std(X, axis=0)
    std[std == 0] = 1.0
    X_scaled = (X - mean) / std
    
    np.random.seed(42)
    n_samples = X_scaled.shape[0]
    
    if n_samples < k:
        k = n_samples
        
    indices = np.random.choice(n_samples, k, replace=False)
    centroids = X_scaled[indices]
    
    labels = np.zeros(n_samples)
    for _ in range(100):
        dists = np.linalg.norm(X_scaled[:, np.newaxis] - centroids, axis=2)
        new_labels = np.argmin(dists, axis=1)
        
        new_centroids = np.zeros_like(centroids)
        for i in range(k):
            members = X_scaled[new_labels == i]
            if len(members) > 0:
                new_centroids[i] = np.mean(members, axis=0)
            else:
                new_centroids[i] = centroids[i]
                
        if np.allclose(centroids, new_centroids):
            labels = new_labels
            break
        centroids = new_centroids
        labels = new_labels
        
    return labels

high_risk_provs = []
med_risk_provs = []
low_risk_provs = []

if not df_twp90_filtered.empty:
    clust_df = df_twp90_filtered.groupby("nama_wilayah").agg(
        avg_twp=("twp90", "mean"),
        std_twp=("twp90", "std")
    ).reset_index().fillna(0)
    
    if len(clust_df) >= 3:
        clust_df["cluster_id"] = run_custom_kmeans(clust_df, ["avg_twp", "std_twp"], k=3)
        cluster_means = clust_df.groupby("cluster_id")["avg_twp"].mean().sort_values().index.tolist()
        cluster_labels = {
            cluster_means[0]: "Kerawanan Rendah",
            cluster_means[1]: "Kerawanan Sedang",
            cluster_means[2]: "Kerawanan Tinggi"
        }
        clust_df["Kategori Kerawanan"] = clust_df["cluster_id"].map(cluster_labels)
        high_risk_provs = clust_df[clust_df["Kategori Kerawanan"] == "Kerawanan Tinggi"]["nama_wilayah"].tolist()
        med_risk_provs = clust_df[clust_df["Kategori Kerawanan"] == "Kerawanan Sedang"]["nama_wilayah"].tolist()
        low_risk_provs = clust_df[clust_df["Kategori Kerawanan"] == "Kerawanan Rendah"]["nama_wilayah"].tolist()

# ─── PETA SEBARAN GEOGRAFIS INDONESIA ──────────────────────────────────────────
st.markdown('<div class="section-title">Peta Risiko Kredit Geografis Indonesia</div>', unsafe_allow_html=True)

if not df_twp90_filtered.empty:
    map_df = df_twp90_filtered.groupby("nama_wilayah")["twp90"].mean().reset_index()
    map_df["latitude"] = map_df["nama_wilayah"].map(lambda x: PROVINCE_COORDS.get(x, (0, 0))[0])
    map_df["longitude"] = map_df["nama_wilayah"].map(lambda x: PROVINCE_COORDS.get(x, (0, 0))[1])
    map_df = map_df[(map_df["latitude"] != 0) | (map_df["longitude"] != 0)]
    
    if not map_df.empty:
        fig_map = px.scatter_geo(
            map_df,
            lat="latitude",
            lon="longitude",
            color="twp90",
            size="twp90",
            hover_name="nama_wilayah",
            color_continuous_scale=["#10b981", "#fbbf24", "#ef4444"],
            labels={"twp90": "Rerata TWP90 (%)"},
            title="Peta Distribusi Tingkat Kerawanan TWP90 per Wilayah"
        )
        fig_map.update_geos(
            scope="asia",
            lonaxis_range=[95.0, 141.0],
            lataxis_range=[-11.0, 6.0],
            showcountries=True,
            showland=True,
            landcolor="#f8fafc",
            showocean=True,
            oceancolor="#e0f2fe",
            showlakes=True,
            lakecolor="#e0f2fe"
        )
        fig_map.update_layout(
            template="plotly_white",
            height=450,
            margin=dict(l=10, r=10, t=40, b=10),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold")
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.warning("Data koordinat provinsi tidak ditemukan.")
else:
    st.info("Pilih periode di sidebar untuk memuat peta.")

# ─── Panel Insight Bisnis Dinamis ──────────────────────────────────────────────
latest_month = df_twp90_filtered["bulan"].max() if not df_twp90_filtered.empty else None

if not latest_month:
    insight_html = "<li>Data untuk periode terpilih belum tersedia. Silakan periksa filter Anda.</li>"
else:
    list_high_provs = ", ".join(high_risk_provs) if high_risk_provs else "Tidak ada"
    insight_html = f"""
    <li><b>Proyeksi Tren Outstanding Pembiayaan:</b> Berdasarkan tren historis, total outstanding bulan depan diproyeksikan akan <b>{out_trend_dir}</b> menjadi sekitar <b>Rp {val_pred/1_000_000:,.2f} T</b> (posisi terakhir Rp {hist_industri['jumlah_outstanding'].iloc[-1]/1_000_000:,.2f} T).</li>
    <li><b>Proyeksi Tren Risiko Kredit:</b> Proyeksi rata-rata TWP90 nasional untuk bulan depan diperkirakan akan <b>{twp_trend_dir}</b> di angka <b>{val_pred_twp:.2f}%</b>. Hal ini menunjukkan indikasi stabilitas yang patut dipantau agar tetap di bawah batas aman OJK (5.0%).</li>
    <li><b>Hasil Klaster Risiko Wilayah:</b> Dari analisis pengelompokan wilayah, terdapat <b>{len(high_risk_provs)} provinsi</b> yang digolongkan dalam <b>Klaster Kerawanan Tinggi</b> (yaitu: {list_high_provs}). Provinsi-provinsi ini memiliki rata-rata TWP90 tinggi disertai volatilitas bulanan yang fluktuatif, sehingga memerlukan evaluasi penyaluran limit dana baru.</li>
    """

st.markdown(f"""
    <div class="insight-card">
        <div class="insight-header">
            <span>\U0001F4A1</span> <b>Analisis Prediktif & Hasil Klasterisasi Wilayah ({st.session_state.get("filter_type", "Bulanan")})</b>
        </div>
        <div class="insight-body">
            <ul>
                {insight_html}
            </ul>
        </div>
    </div>
""", unsafe_allow_html=True)

# ─── PREDIKSI TREN KREDIT (FORECASTING) ────────────────────────────────────────
st.markdown('<div class="section-title">Prediksi Tren Outstanding & Risiko TWP90 Nasional</div>', unsafe_allow_html=True)
col_l, col_r = st.columns(2)

with col_l:
    if not hist_industri.empty:
        st.metric(
            label=f"Proyeksi Outstanding Bulan Depan ({next_b})",
            value=f"Rp {val_pred/1_000_000:,.2f} T",
            delta=f"{(val_pred - past_out['Nilai'].iloc[-1])/1_000_000:,.2f} T (Tren Linear)"
        )
        
        fig_pred_out = go.Figure()
        fig_pred_out.add_trace(go.Scatter(
            x=past_out["Bulan"],
            y=past_out["Nilai"],
            mode="lines+markers",
            name="Historis",
            line=dict(color="#1e3a5f", width=3)
        ))
        
        connect_df = pd.concat([past_out.tail(1), pred_out], ignore_index=True)
        fig_pred_out.add_trace(go.Scatter(
            x=connect_df["Bulan"],
            y=connect_df["Nilai"],
            mode="lines+markers",
            name="Prediksi",
            line=dict(color="#38bdf8", width=3, dash="dash")
        ))
        
        fig_pred_out.update_layout(
            template="plotly_white",
            title="Model Tren Linear Outstanding Pembiayaan",
            xaxis_title="Periode",
            yaxis_title="Outstanding (Rp Juta)",
            height=300,
            margin=dict(l=40, r=40, t=50, b=40),
            title_font=dict(size=13, color="#0f172a", family="sans-serif", weight="bold"),
            xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
            yaxis=dict(showgrid=True, gridcolor="#f1f5f9", tickformat=",.0f")
        )
        st.plotly_chart(fig_pred_out, use_container_width=True)

with col_r:
    if not hist_twp.empty:
        st.metric(
            label=f"Proyeksi Rerata TWP90 Bulan Depan ({next_b_twp})",
            value=f"{val_pred_twp:.2f}%",
            delta=f"{val_pred_twp - past_twp['Nilai'].iloc[-1]:.2f}% (Tren Linear)",
            delta_color="inverse"
        )
        
        fig_pred_twp = go.Figure()
        fig_pred_twp.add_trace(go.Scatter(
            x=past_twp["Bulan"],
            y=past_twp["Nilai"],
            mode="lines+markers",
            name="Historis",
            line=dict(color="#ef4444", width=3)
        ))
        
        connect_df_twp = pd.concat([past_twp.tail(1), pred_twp], ignore_index=True)
        fig_pred_twp.add_trace(go.Scatter(
            x=connect_df_twp["Bulan"],
            y=connect_df_twp["Nilai"],
            mode="lines+markers",
            name="Prediksi",
            line=dict(color="#38bdf8", width=3, dash="dash")
        ))
        
        fig_pred_twp.add_hline(
            y=5.0,
            line_dash="dot",
            line_color="#475569",
            annotation_text="Ambang Batas OJK (5%)",
            annotation_position="bottom right"
        )
        
        fig_pred_twp.update_layout(
            template="plotly_white",
            title="Model Tren Linear Tingkat Risiko TWP90",
            xaxis_title="Periode",
            yaxis_title="TWP90 (%)",
            height=300,
            margin=dict(l=40, r=40, t=50, b=40),
            title_font=dict(size=13, color="#0f172a", family="sans-serif", weight="bold"),
            xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
            yaxis=dict(showgrid=True, gridcolor="#f1f5f9")
        )
        st.plotly_chart(fig_pred_twp, use_container_width=True)

# ─── KLASTERISASI RISIKO WILAYAH (CUSTOM K-MEANS) ─────────────────────────────
st.markdown('<div class="section-title">Klasterisasi Risiko Wilayah Provinsi</div>', unsafe_allow_html=True)
st.write("Mengelompokkan provinsi di Indonesia menjadi 3 tingkat kerawanan berdasarkan **Rata-rata Tingkat TWP90** dan **Volatilitas Risiko** (Standard Deviasi) sepanjang tahun berjalan.")

if not df_twp90_filtered.empty:
    if len(clust_df) >= 3:
        color_map_clust = {
            "Kerawanan Rendah": "#10b981",
            "Kerawanan Sedang": "#f59e0b",
            "Kerawanan Tinggi": "#ef4444"
        }
        
        fig_scatter = px.scatter(
            clust_df,
            x="avg_twp",
            y="std_twp",
            color="Kategori Kerawanan",
            hover_name="nama_wilayah",
            color_discrete_map=color_map_clust,
            title="Klasterisasi Wilayah Berdasarkan Risiko TWP90",
            labels={"avg_twp": "Rerata TWP90 (%)", "std_twp": "Volatilitas Risiko (Std Dev)"}
        )
        fig_scatter.update_traces(marker=dict(size=12, opacity=0.85, line=dict(width=1, color="DarkSlateGrey")))
        fig_scatter.update_layout(
            template="plotly_white",
            height=360,
            margin=dict(l=40, r=40, t=50, b=40),
            legend=dict(orientation="h", y=1.1),
            title_font=dict(size=14, color="#0f172a", family="sans-serif", weight="bold"),
            xaxis=dict(showgrid=True, gridcolor="#f1f5f9"),
            yaxis=dict(showgrid=True, gridcolor="#f1f5f9")
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        st.markdown("#### Detail Sebaran Klaster Provinsi")
        
        col_t1, col_t2, col_t3 = st.columns(3)
        
        for idx, cat_name in enumerate(["Kerawanan Tinggi", "Kerawanan Sedang", "Kerawanan Rendah"]):
            with [col_t1, col_t2, col_t3][idx]:
                prov_list = clust_df[clust_df["Kategori Kerawanan"] == cat_name]["nama_wilayah"].tolist()
                st.markdown(f"**{cat_name} ({len(prov_list)} Provinsi):**")
                if prov_list:
                    st.write(", ".join(prov_list))
                else:
                    st.write("Tidak ada wilayah")
    else:
        st.info("Data wilayah tidak mencukupi untuk melakukan analisis klaster.")
else:
    st.info("Pilih periode di sidebar.")

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
    <hr style="margin-top: 30px; margin-bottom: 15px; border-color: #cbd5e1;" />
    <div style="text-align: center; color: #94a3b8; font-size: 0.8rem;">
        Dashboard LPBBTI P2P Lending 2026 | Modul Analisis Prediktif & Clustering Wilayah
    </div>
""", unsafe_allow_html=True)
