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

def init_session_state(data):
    """Menginisialisasi session state secara aman untuk menghindari KeyError/AttributeError."""
    dim_waktu = data["dim_waktu"]
    kuartal_opts = sorted(dim_waktu["kuartal"].unique().tolist())
    semester_opts = sorted(dim_waktu["semester"].unique().tolist())
    bulan_opts = sorted(dim_waktu["bulan"].unique().tolist())

    if "filter_type" not in st.session_state:
        st.session_state["filter_type"] = "Bulanan"
    if "sel_bulan" not in st.session_state:
        st.session_state["sel_bulan"] = [bulan_opts[-1]]
    if "sel_kuartal" not in st.session_state:
        st.session_state["sel_kuartal"] = [kuartal_opts[-1]]
    if "sel_semester" not in st.session_state:
        st.session_state["sel_semester"] = semester_opts[-1]

def render_sidebar(data):
    """Merender logo, filter data di sidebar, dan menyimpan filter ke session_state."""
    # Pastikan state terinisialisasi terlebih dahulu
    init_session_state(data)

    st.sidebar.markdown("""
        <div style="text-align: center; margin-bottom: 25px;">
            <div style="display: inline-block; background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%); padding: 12px 24px; border-radius: 14px; box-shadow: 0 4px 15px rgba(79, 172, 254, 0.25); margin-bottom: 12px;">
                <h2 style="color: white; margin: 0; font-weight: 850; font-size: 1.6rem; letter-spacing: 0.05em;">LPBBTI</h2>
            </div>
            <p style="font-size: 0.825rem; color: #f8fafc; margin: 0; font-weight: 700; text-transform: uppercase; letter-spacing: 0.075em;">
                P2P Lending Analytics
            </p>
            <p style="font-size: 0.725rem; color: #94a3b8; margin-top: 3px; font-weight: 500;">
                Otoritas Pengawasan Keuangan
            </p>
        </div>
        <hr style="margin-top: 0; margin-bottom: 20px; border-color: #334155; opacity: 0.5;" />
    """, unsafe_allow_html=True)

    st.sidebar.markdown("<h3 style='color: #f8fafc; font-size: 1.05rem; margin-bottom: 15px; font-weight: 700;'>Filter Periode</h3>", unsafe_allow_html=True)

    # Ambil pilihan dari data dimensi
    dim_waktu = data["dim_waktu"]
    kuartal_opts = sorted(dim_waktu["kuartal"].unique().tolist())
    semester_opts = sorted(dim_waktu["semester"].unique().tolist())
    bulan_opts = sorted(dim_waktu["bulan"].unique().tolist())

    # Pilihan Tingkat Periode
    filter_types = ["Bulanan", "Kuartalan", "Semesteran", "Tahunan (Semua)"]
    curr_type = st.session_state.get("filter_type", "Bulanan")
    if curr_type not in filter_types:
        curr_type = "Bulanan"

    st.sidebar.radio(
        "Tingkat Periode:",
        filter_types,
        index=filter_types.index(curr_type),
        key="filter_type"
    )

    st.sidebar.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)

    # Render filter input berdasarkan tipe filter
    type_selected = st.session_state.get("filter_type", "Bulanan")
    if type_selected == "Bulanan":
        st.sidebar.multiselect(
            "Pilih Bulan", 
            bulan_opts, 
            default=st.session_state.get("sel_bulan", [bulan_opts[-1]]),
            key="sel_bulan"
        )
    elif type_selected == "Kuartalan":
        st.sidebar.multiselect(
            "Pilih Kuartal", 
            kuartal_opts, 
            default=st.session_state.get("sel_kuartal", [kuartal_opts[-1]]),
            key="sel_kuartal"
        )
    elif type_selected == "Semesteran":
        curr_sem = st.session_state.get("sel_semester", semester_opts[-1])
        if curr_sem not in semester_opts:
            curr_sem = semester_opts[-1]
        st.sidebar.selectbox(
            "Pilih Semester", 
            semester_opts, 
            index=semester_opts.index(curr_sem),
            key="sel_semester"
        )

    st.sidebar.markdown("<hr style='border-color: #334155; margin-top: 30px; margin-bottom: 15px; opacity: 0.5;' />", unsafe_allow_html=True)
    st.sidebar.caption("Data Source: PostgreSQL (ETL: Pentaho)")
    st.sidebar.caption("Periode Analisis: Tahun 2025")

def apply_filters(df, col_bulan="bulan"):
    """Menerapkan filter yang ada di session_state ke dataframe target."""
    if df.empty:
        return df

    filtered_df = df.copy()
    filter_type = st.session_state.get("filter_type", "Bulanan")

    # 1. Filter Bulanan
    if filter_type == "Bulanan":
        sel_bulan = st.session_state.get("sel_bulan", [])
        if sel_bulan:
            filtered_df = filtered_df[filtered_df[col_bulan].isin(sel_bulan)]
        else:
            filtered_df = filtered_df.iloc[0:0]

    # 2. Filter Kuartalan
    elif filter_type == "Kuartalan":
        sel_kuartal = st.session_state.get("sel_kuartal", [])
        if sel_kuartal and "kuartal" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["kuartal"].isin(sel_kuartal)]
        else:
            filtered_df = filtered_df.iloc[0:0]

    # 3. Filter Semesteran
    elif filter_type == "Semesteran":
        sel_semester = st.session_state.get("sel_semester", "")
        if sel_semester and "semester" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["semester"] == sel_semester]

    # 4. Tahunan (Semua) - tidak memfilter baris waktu
    return filtered_df

def apply_custom_css():
    """Menyisipkan CSS kustom ke halaman untuk tampilan visual yang premium."""
    st.markdown("""
        <style>
            /* Mengimpor Google Font */
            @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
            
            /* Terapkan font global */
            html, body, [class*="css"], .stMarkdown {
                font-family: 'Plus Jakarta Sans', sans-serif !important;
            }
            
            /* Mengatur background global */
            .main {
                background-color: #f8fafc;
            }
            
            /* Desain Sidebar Kustom */
            [data-testid="stSidebar"] {
                background-color: #0f172a !important;
            }
            [data-testid="stSidebar"] * {
                color: #f8fafc !important;
            }
            [data-testid="stSidebar"] .stRadio label, 
            [data-testid="stSidebar"] .stSelectbox label, 
            [data-testid="stSidebar"] .stMultiSelect label {
                color: #cbd5e1 !important;
                font-weight: 600 !important;
                font-size: 0.9rem !important;
            }
            
            /* Section Title */
            .section-title {
                font-size: 1.3rem;
                font-weight: 800;
                color: #0f172a;
                margin-top: 2.2rem;
                margin-bottom: 1rem;
                border-left: 6px solid #4facfe;
                padding-left: 14px;
                letter-spacing: -0.02em;
            }
            
            /* KPI Card Premium (Glassmorphism) */
            div.kpi-card {
                background: rgba(255, 255, 255, 0.85);
                backdrop-filter: blur(10px);
                border-radius: 16px;
                padding: 24px;
                box-shadow: 0 4px 6px -1px rgba(0,0,0,0.02), 0 2px 4px -2px rgba(0,0,0,0.02), inset 0 0 0 1px rgba(255,255,255,0.7);
                border: 1px solid #e2e8f0;
                text-align: left;
                margin-bottom: 12px;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }
            div.kpi-card:hover {
                transform: translateY(-4px);
                box-shadow: 0 12px 20px -5px rgba(0,0,0,0.08), 0 8px 8px -5px rgba(0,0,0,0.06);
                border-color: #38bdf8;
                background: #ffffff;
            }
            .kpi-title {
                font-size: 0.8rem;
                font-weight: 700;
                color: #64748b;
                margin-bottom: 6px;
                text-transform: uppercase;
                letter-spacing: 0.075em;
            }
            .kpi-value {
                font-size: 1.85rem;
                font-weight: 800;
                color: #0f172a;
                line-height: 1.25;
            }
            .kpi-desc {
                font-size: 0.75rem;
                color: #64748b;
                margin-top: 8px;
                display: flex;
                align-items: center;
                gap: 6px;
                font-weight: 500;
            }
            
            /* Premium Insight Container */
            .insight-card {
                background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
                border-left: 5px solid #4facfe;
                border-radius: 14px;
                padding: 22px;
                margin-top: 15px;
                margin-bottom: 25px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.02), inset 0 0 0 1px rgba(255,255,255,0.6);
            }
            .insight-header {
                font-weight: 750;
                font-size: 1.05rem;
                color: #0f172a;
                margin-bottom: 12px;
                display: flex;
                align-items: center;
                gap: 8px;
            }
            .insight-body {
                font-size: 0.925rem;
                color: #334155;
                line-height: 1.6;
            }
            .insight-body ul {
                margin-top: 8px;
                margin-bottom: 0;
                padding-left: 20px;
            }
            .insight-body li {
                margin-bottom: 8px;
            }
            
            /* Badge level risiko */
            .badge-high {
                background-color: #fee2e2;
                color: #ef4444;
                padding: 4px 10px;
                border-radius: 8px;
                font-weight: 700;
                font-size: 0.75rem;
            }
            .badge-med {
                background-color: #fef3c7;
                color: #d97706;
                padding: 4px 10px;
                border-radius: 8px;
                font-weight: 700;
                font-size: 0.75rem;
            }
            .badge-low {
                background-color: #dcfce7;
                color: #16a34a;
                padding: 4px 10px;
                border-radius: 8px;
                font-weight: 700;
                font-size: 0.75rem;
            }
            
            /* Perbaiki padding tabs streamlit */
            .stTabs [data-baseweb="tab-list"] {
                gap: 10px;
            }
            .stTabs [data-baseweb="tab"] {
                height: 45px;
                white-space: pre-wrap;
                background-color: #f1f5f9;
                border-radius: 10px 10px 0px 0px;
                padding: 10px 20px;
                font-weight: 600;
                color: #475569;
                border: 1px solid #e2e8f0;
                border-bottom: none;
                transition: all 0.2s ease;
            }
            .stTabs [aria-selected="true"] {
                background-color: white !important;
                color: #4facfe !important;
                font-weight: 700 !important;
                border-top: 3px solid #4facfe !important;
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
