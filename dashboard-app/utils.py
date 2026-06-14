import os
import pandas as pd
import streamlit as st

# Resolve path to the dataset folder
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(CURRENT_DIR)
DATASET_DIR = os.path.join(ROOT_DIR, "dataset")

@st.cache_data
def load_all_data_v2():
    """Memuat dan menggabungkan semua data CSV dari folder dataset."""
    data = {}
    csv_files = [
        "dim_waktu", "dim_wilayah", "dim_kualitas", "dim_gender", "dim_usia",
        "dim_industri", "dim_kerjasama", "dim_pemberi",
        "fact_industri", "fact_kerjasama", "fact_pemberi", "fact_twp90",
        "fact_gender", "fact_usia"
    ]
    
    # Load each CSV table
    for name in csv_files:
        csv_path = os.path.join(DATASET_DIR, f"{name}.csv")
        if os.path.exists(csv_path):
            df = pd.read_csv(csv_path)
            # Preprocessing sederhana: bersihkan data, tangani null, ganti nama jika perlu
            df = df.ffill().bfill().fillna(0)
            data[name] = df
        else:
            # Fallback jika file tidak ditemukan
            st.warning(f"File dataset {name}.csv tidak ditemukan di {DATASET_DIR}")
            data[name] = pd.DataFrame()
            
    # Lakukan merge tabel fakta dengan tabel dimensi untuk keperluan visualisasi.
    # Agar tidak terjadi tabrakan kolom (overlap) yang menghasilkan suffix _x / _y,
    # kita batasi tabel fakta hanya pada kolom aslinya terlebih dahulu.
    if not data["fact_industri"].empty:
        cols = ["id_waktu", "id_jenis_industri", "jumlah_outstanding"]
        data["fact_industri"] = data["fact_industri"][cols] \
            .merge(data["dim_waktu"], on="id_waktu", how="inner") \
            .merge(data["dim_industri"], on="id_jenis_industri", how="inner")

    if not data["fact_kerjasama"].empty:
        cols = ["id_waktu", "id_kerjasama", "jumlah_rekening"]
        data["fact_kerjasama"] = data["fact_kerjasama"][cols] \
            .merge(data["dim_waktu"], on="id_waktu", how="inner") \
            .merge(data["dim_kerjasama"], on="id_kerjasama", how="inner")

    if not data["fact_pemberi"].empty:
        cols = ["id_waktu", "id_kategori_pemberi", "jumlah_outstanding"]
        data["fact_pemberi"] = data["fact_pemberi"][cols] \
            .merge(data["dim_waktu"], on="id_waktu", how="inner") \
            .merge(data["dim_pemberi"], on="id_kategori_pemberi", how="inner")

    if not data["fact_twp90"].empty:
        cols = ["id_waktu", "id_wilayah", "twp90"]
        data["fact_twp90"] = data["fact_twp90"][cols] \
            .merge(data["dim_waktu"], on="id_waktu", how="inner") \
            .merge(data["dim_wilayah"], on="id_wilayah", how="inner")

    if not data["fact_gender"].empty:
        cols = ["id_waktu", "id_kualitas", "id_gender", "jumlah_rekening"]
        data["fact_gender"] = data["fact_gender"][cols] \
            .merge(data["dim_waktu"], on="id_waktu", how="inner") \
            .merge(data["dim_kualitas"], on="id_kualitas", how="inner") \
            .merge(data["dim_gender"], on="id_gender", how="inner")

    if not data["fact_usia"].empty:
        cols = ["id_waktu", "id_kualitas", "id_usia", "jumlah_rekening"]
        data["fact_usia"] = data["fact_usia"][cols] \
            .merge(data["dim_waktu"], on="id_waktu", how="inner") \
            .merge(data["dim_kualitas"], on="id_kualitas", how="inner") \
            .merge(data["dim_usia"], on="id_usia", how="inner")
            
    return data

def render_sidebar(data):
    """Merender logo, filter data di sidebar, dan menyimpan filter ke session_state."""
    st.sidebar.markdown("""
        <div style="text-align: center; margin-bottom: 20px;">
            <h2 style="color: #1e3a5f; margin-bottom: 0;">LPBBTI</h2>
            <p style="font-size: 0.85rem; color: #64748b; margin-top: 5px; font-weight: 500;">
                P2P Lending Analytics Indonesia
            </p>
        </div>
        <hr style="margin-top: 0; margin-bottom: 15px; border-color: #cbd5e1;" />
    """, unsafe_allow_html=True)

    st.sidebar.markdown("### Filter Periode")

    # Ambil pilihan dari data dimensi
    dim_waktu = data["dim_waktu"]
    kuartal_opts = ["Semua"] + sorted(dim_waktu["kuartal"].unique().tolist())
    semester_opts = ["Semua"] + sorted(dim_waktu["semester"].unique().tolist())
    bulan_opts = sorted(dim_waktu["bulan"].unique().tolist())

    # Inisialisasi session state jika belum ada
    if "sel_kuartal" not in st.session_state:
        st.session_state.sel_kuartal = "Semua"
    if "sel_semester" not in st.session_state:
        st.session_state.sel_semester = "Semua"
    if "sel_bulan" not in st.session_state:
        st.session_state.sel_bulan = [bulan_opts[-1]]  # default ke bulan terbaru saja agar tidak overwhelm

    # Pilihan filter
    st.session_state.sel_kuartal = st.sidebar.selectbox(
        "Kuartal", 
        kuartal_opts, 
        index=kuartal_opts.index(st.session_state.sel_kuartal)
    )
    st.session_state.sel_semester = st.sidebar.selectbox(
        "Semester", 
        semester_opts, 
        index=semester_opts.index(st.session_state.sel_semester)
    )
    st.session_state.sel_bulan = st.sidebar.multiselect(
        "Bulan", 
        bulan_opts, 
        default=st.session_state.sel_bulan
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("Data Source: PostgreSQL (ETL: Pentaho)")
    st.sidebar.caption("Periode Analisis: Tahun 2025")

def apply_filters(df, col_bulan="bulan"):
    """Menerapkan filter yang ada di session_state ke dataframe target."""
    if df.empty:
        return df

    print("DEBUG apply_filters columns:", list(df.columns))
    filtered_df = df.copy()

    # 1. Filter Bulan
    if st.session_state.sel_bulan:
        filtered_df = filtered_df[filtered_df[col_bulan].isin(st.session_state.sel_bulan)]

    # 2. Filter Kuartal
    if st.session_state.sel_kuartal != "Semua" and "kuartal" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["kuartal"] == st.session_state.sel_kuartal]

    # 3. Filter Semester
    if st.session_state.sel_semester != "Semua" and "semester" in filtered_df.columns:
        filtered_df = filtered_df[filtered_df["semester"] == st.session_state.sel_semester]

    return filtered_df

def apply_custom_css():
    """Menyisipkan CSS kustom ke halaman untuk tampilan visual yang premium."""
    st.markdown("""
        <style>
            /* Mengatur background global */
            .main {
                background-color: #f8fafc;
            }
            
            /* Section Title */
            .section-title {
                font-size: 1.25rem;
                font-weight: 700;
                color: #1e3a5f;
                margin-top: 1.8rem;
                margin-bottom: 0.8rem;
                border-left: 5px solid #1e3a5f;
                padding-left: 12px;
            }
            
            /* KPI Card Premium */
            div.kpi-card {
                background: white;
                border-radius: 12px;
                padding: 22px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.05), 0 1px 2px rgba(0,0,0,0.03);
                border: 1px solid #e2e8f0;
                text-align: left;
                margin-bottom: 12px;
                transition: all 0.25s ease;
            }
            div.kpi-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 10px 20px rgba(0,0,0,0.06);
                border-color: #cbd5e1;
            }
            .kpi-title {
                font-size: 0.85rem;
                font-weight: 600;
                color: #64748b;
                margin-bottom: 8px;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }
            .kpi-value {
                font-size: 1.75rem;
                font-weight: 700;
                color: #0f172a;
                line-height: 1.2;
            }
            .kpi-desc {
                font-size: 0.75rem;
                color: #94a3b8;
                margin-top: 6px;
                display: flex;
                align-items: center;
                gap: 4px;
            }
            
            /* Badge level risiko */
            .badge-high {
                background-color: #fee2e2;
                color: #ef4444;
                padding: 2px 8px;
                border-radius: 6px;
                font-weight: 600;
            }
            .badge-med {
                background-color: #fef3c7;
                color: #d97706;
                padding: 2px 8px;
                border-radius: 6px;
                font-weight: 600;
            }
            .badge-low {
                background-color: #dcfce7;
                color: #16a34a;
                padding: 2px 8px;
                border-radius: 6px;
                font-weight: 600;
            }
        </style>
    """, unsafe_allow_html=True)

def render_kpi_card(title, value, subtitle=""):
    """Fungsi pembantu untuk merender KPI Card dengan CSS kustom."""
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-title">{title}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-desc">{subtitle}</div>
        </div>
    """, unsafe_allow_html=True)
