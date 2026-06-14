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
from utils import load_all_data_v2, render_sidebar, apply_filters, apply_custom_css, render_kpi_card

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
except Exception as e:
    st.error(f"Gagal memuat data: {e}")
    st.stop()

# ─── Render Sidebar & Filter ──────────────────────────────────────────────────
render_sidebar(data)

# Terapkan filter ke data TWP90
df_twp90_filtered = apply_filters(data["fact_twp90"])

# ─── Header Halaman ───────────────────────────────────────────────────────────
st.markdown("""
    <div style="margin-bottom: 25px;">
        <h1 style="color: #1e3a5f; font-weight: 800; margin-bottom: 5px;">Prediksi dan Klasterisasi Risiko</h1>
        <p style="color: #64748b; font-size: 1.05rem; margin-top: 0;">
            Pemodelan prediktif tren kredit nasional, pengelompokan wilayah berdasarkan indikator risiko, dan visualisasi pemetaan geografis Indonesia.
        </p>
    </div>
""", unsafe_allow_html=True)

# ─── PETA SEBARAN GEOGRAFIS INDONESIA ──────────────────────────────────────────
st.markdown('<div class="section-title">Peta Risiko Kredit Geografis Indonesia</div>', unsafe_allow_html=True)

if not df_twp90_filtered.empty:
    # Agregasi data TWP90 per wilayah untuk pemetaan
    map_df = df_twp90_filtered.groupby("nama_wilayah")["twp90"].mean().reset_index()
    
    # Tambahkan koordinat
    map_df["latitude"] = map_df["nama_wilayah"].map(lambda x: PROVINCE_COORDS.get(x, (0, 0))[0])
    map_df["longitude"] = map_df["nama_wilayah"].map(lambda x: PROVINCE_COORDS.get(x, (0, 0))[1])
    
    # Filter out data yang tidak memiliki koordinat valid (0, 0)
    map_df = map_df[(map_df["latitude"] != 0) | (map_df["longitude"] != 0)]
    
    if not map_df.empty:
        # Plot bubble map menggunakan scatter_geo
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
        
        # Konfigurasi agar berfokus ke Indonesia
        fig_map.update_geos(
            scope="asia",
            lonaxis_range=[95.0, 141.0],  # Batas longitude Indonesia
            lataxis_range=[-11.0, 6.0],   # Batas latitude Indonesia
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
            margin=dict(l=10, r=10, t=40, b=10)
        )
        st.plotly_chart(fig_map, use_container_width=True)
    else:
        st.warning("Data koordinat provinsi tidak ditemukan.")
else:
    st.info("Pilih bulan di sidebar untuk memuat peta.")

# ─── PREDIKSI TREN KREDIT (FORECASTING) ────────────────────────────────────────
st.markdown('<div class="section-title">Prediksi Tren Outstanding & Risiko TWP90 Nasional</div>', unsafe_allow_html=True)
col_l, col_r = st.columns(2)

# Ambil data historis lengkap tanpa filter agar prediksi tren jangka panjang lebih valid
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

with col_l:
    if not hist_industri.empty:
        past_out, pred_out, next_b, val_pred = generate_forecast(hist_industri, "jumlah_outstanding")
        
        # Tampilkan card info prediksi
        st.metric(
            label=f"Proyeksi Outstanding Bulan Depan ({next_b})",
            value=f"Rp {val_pred/1_000_000:,.2f} T",
            delta=f"{(val_pred - past_out['Nilai'].iloc[-1])/1_000_000:,.2f} T (Tren Linear)"
        )
        
        # Plot diagram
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
            line=dict(color="#d97706", width=3, dash="dash")
        ))
        
        fig_pred_out.update_layout(
            template="plotly_white",
            title="Model Tren Linear Outstanding Pembiayaan",
            xaxis_title="Periode",
            yaxis_title="Outstanding (Rp Juta)",
            height=300,
            margin=dict(l=40, r=40, t=50, b=40)
        )
        st.plotly_chart(fig_pred_out, use_container_width=True)

with col_r:
    if not hist_twp.empty:
        past_twp, pred_twp, next_b_twp, val_pred_twp = generate_forecast(hist_twp, "twp90")
        
        # Tampilkan card info prediksi
        st.metric(
            label=f"Proyeksi Rerata TWP90 Bulan Depan ({next_b_twp})",
            value=f"{val_pred_twp:.2f}%",
            delta=f"{val_pred_twp - past_twp['Nilai'].iloc[-1]:.2f}% (Tren Linear)",
            delta_color="inverse"
        )
        
        # Plot diagram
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
            line=dict(color="#d97706", width=3, dash="dash")
        ))
        
        # Garis OJK 5%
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
            margin=dict(l=40, r=40, t=50, b=40)
        )
        st.plotly_chart(fig_pred_twp, use_container_width=True)

# ─── KLASTERISASI RISIKO WILAYAH (CUSTOM K-MEANS) ─────────────────────────────
st.markdown('<div class="section-title">Klasterisasi Risiko Wilayah Provinsi</div>', unsafe_allow_html=True)
st.write("Mengelompokkan provinsi di Indonesia menjadi 3 tingkat kerawanan berdasarkan **Rata-rata Tingkat TWP90** dan **Volatilitas Risiko** (Standard Deviasi) sepanjang tahun berjalan.")

if not df_twp90_filtered.empty:
    # Agregasi untuk clustering
    clust_df = df_twp90_filtered.groupby("nama_wilayah").agg(
        avg_twp=("twp90", "mean"),
        std_twp=("twp90", "std")
    ).reset_index()
    
    # Isi NaN std dengan 0 (untuk wilayah yang datanya sedikit)
    clust_df = clust_df.fillna(0)
    
    # Definisikan algoritma KMeans kustom
    def run_custom_kmeans(df, features, k=3):
        # Ambil numpy array
        X = df[features].values.copy()
        
        # Standardisasi (Z-score)
        mean = np.mean(X, axis=0)
        std = np.std(X, axis=0)
        std[std == 0] = 1.0
        X_scaled = (X - mean) / std
        
        # Seed untuk konsistensi
        np.random.seed(42)
        n_samples = X_scaled.shape[0]
        
        if n_samples < k:
            k = n_samples
            
        # Pilih centroid awal secara acak dari sampel
        indices = np.random.choice(n_samples, k, replace=False)
        centroids = X_scaled[indices]
        
        labels = np.zeros(n_samples)
        for _ in range(100):
            # Jarak Euclidean ke setiap centroid
            dists = np.linalg.norm(X_scaled[:, np.newaxis] - centroids, axis=2)
            new_labels = np.argmin(dists, axis=1)
            
            # Hitung ulang centroid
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

    # Jalankan clustering jika data cukup
    if len(clust_df) >= 3:
        clust_df["cluster_id"] = run_custom_kmeans(clust_df, ["avg_twp", "std_twp"], k=3)
        
        # Untuk memberikan penamaan klaster yang logis, kita urutkan klaster berdasarkan avg_twp rata-rata klaster tersebut
        cluster_means = clust_df.groupby("cluster_id")["avg_twp"].mean().sort_values().index.tolist()
        
        # Map cluster_id ke label interpretatif
        cluster_labels = {
            cluster_means[0]: "Kerawanan Rendah",
            cluster_means[1]: "Kerawanan Sedang",
            cluster_means[2]: "Kerawanan Tinggi"
        }
        clust_df["Kategori Kerawanan"] = clust_df["cluster_id"].map(cluster_labels)
        
        # Visualisasi scatter plot hasil klasterisasi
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
            legend=dict(orientation="h", y=1.1)
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # Tampilkan tabel rangkuman
        st.markdown("#### Detail Sebaran Klaster Provinsi")
        
        # Pisahkan kolom untuk tampilan tabel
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
    st.info("Pilih bulan di sidebar.")

# ─── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
    <hr style="margin-top: 30px; margin-bottom: 15px; border-color: #cbd5e1;" />
    <div style="text-align: center; color: #94a3b8; font-size: 0.8rem;">
        Dashboard LPBBTI P2P Lending 2026 | Modul Analisis Prediktif & Clustering Wilayah
    </div>
""", unsafe_allow_html=True)
