import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np

st.set_page_config(page_title="9-Box Grid", layout="wide")

st.title("Matriks 9-Box: Kinerja vs Potensi/Kompetensi")

# -----------------------------
# 1. Input Data atau Upload
# -----------------------------
st.sidebar.header("⚙️ Pengaturan Data")
input_method = st.sidebar.radio("Pilih metode input:", ["Data Contoh", "Input Manual", "Upload CSV"])

if input_method == "Data Contoh":
    # Data kandidat dengan nilai numerik (lebih bervariasi)
    np.random.seed(42)
    data = [
        {"nama": "Andi", "nilai_kinerja": 85, "nilai_potensi": 90},
        {"nama": "Budi", "nilai_kinerja": 88, "nilai_potensi": 65},
        {"nama": "Citra", "nilai_kinerja": 92, "nilai_potensi": 45},
        {"nama": "Dina", "nilai_kinerja": 70, "nilai_potensi": 88},
        {"nama": "Eko", "nilai_kinerja": 65, "nilai_potensi": 60},
        {"nama": "Fara", "nilai_kinerja": 68, "nilai_potensi": 40},
        {"nama": "Gina", "nilai_kinerja": 45, "nilai_potensi": 85},
        {"nama": "Hadi", "nilai_kinerja": 50, "nilai_potensi": 55},
        {"nama": "Irma", "nilai_kinerja": 35, "nilai_potensi": 38},
        {"nama": "Joko", "nilai_kinerja": 78, "nilai_potensi": 72},
        {"nama": "Lina", "nilai_kinerja": 42, "nilai_potensi": 68},
        {"nama": "Maya", "nilai_kinerja": 95, "nilai_potensi": 92},
        {"nama": "Nando", "nilai_kinerja": 82, "nilai_potensi": 78},
        {"nama": "Oki", "nilai_kinerja": 55, "nilai_potensi": 48},
        {"nama": "Putri", "nilai_kinerja": 75, "nilai_potensi": 82},
    ]
    df = pd.DataFrame(data)

elif input_method == "Upload CSV":
    uploaded_file = st.sidebar.file_uploader("Upload file CSV", type=['csv'])
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        if not all(col in df.columns for col in ['nama', 'nilai_kinerja', 'nilai_potensi']):
            st.error("CSV harus memiliki kolom: nama, nilai_kinerja, nilai_potensi")
            st.stop()
    else:
        st.info("Silakan upload file CSV dengan format: nama, nilai_kinerja, nilai_potensi")
        st.stop()

else:  # Input Manual
    st.sidebar.subheader("Tambah Kandidat")
    num_kandidat = st.sidebar.number_input("Jumlah kandidat:", min_value=1, max_value=50, value=5)
    
    data = []
    for i in range(num_kandidat):
        with st.sidebar.expander(f"Kandidat {i+1}"):
            nama = st.text_input(f"Nama", value=f"Kandidat {i+1}", key=f"nama_{i}")
            kinerja = st.slider(f"Nilai Kinerja", 0, 100, 50, key=f"kinerja_{i}")
            potensi = st.slider(f"Nilai Potensi", 0, 100, 50, key=f"potensi_{i}")
            data.append({"nama": nama, "nilai_kinerja": kinerja, "nilai_potensi": potensi})
    
    df = pd.DataFrame(data)

# -----------------------------
# 2. Pengaturan Threshold
# -----------------------------
st.sidebar.header("📊 Threshold Kategorisasi")
st.sidebar.markdown("*Atur batas nilai untuk setiap kategori*")

# Threshold untuk Kinerja
st.sidebar.subheader("Kinerja")
kinerja_threshold_low = st.sidebar.number_input("Batas Bawah → Sesuai", min_value=0, max_value=100, value=60)
kinerja_threshold_high = st.sidebar.number_input("Batas Sesuai → Atas", min_value=0, max_value=100, value=80)

# Threshold untuk Potensi
st.sidebar.subheader("Potensi/Kompetensi")
potensi_threshold_low = st.sidebar.number_input("Batas Rendah → Menengah", min_value=0, max_value=100, value=60)
potensi_threshold_high = st.sidebar.number_input("Batas Menengah → Tinggi", min_value=0, max_value=100, value=80)

# -----------------------------
# 3. Kategorisasi berdasarkan nilai
# -----------------------------
def kategorisasi_kinerja(nilai):
    if nilai < kinerja_threshold_low:
        return "DI BAWAH EKSPEKTASI"
    elif nilai < kinerja_threshold_high:
        return "SESUAI EKSPEKTASI"
    else:
        return "DI ATAS EKSPEKTASI"

def kategorisasi_potensi(nilai):
    if nilai < potensi_threshold_low:
        return "RENDAH"
    elif nilai < potensi_threshold_high:
        return "MENENGAH"
    else:
        return "TINGGI"

def get_grid_position(nilai_kinerja, nilai_potensi):
    """Tentukan posisi grid (1-3) berdasarkan nilai"""
    if nilai_kinerja < kinerja_threshold_low:
        y_grid = 1
    elif nilai_kinerja < kinerja_threshold_high:
        y_grid = 2
    else:
        y_grid = 3
    
    if nilai_potensi < potensi_threshold_low:
        x_grid = 1
    elif nilai_potensi < potensi_threshold_high:
        x_grid = 2
    else:
        x_grid = 3
    
    return x_grid, y_grid

# Terapkan kategorisasi
df["kinerja"] = df["nilai_kinerja"].apply(kategorisasi_kinerja)
df["potensi"] = df["nilai_potensi"].apply(kategorisasi_potensi)
df[["x_grid", "y_grid"]] = df.apply(lambda row: pd.Series(get_grid_position(row["nilai_kinerja"], row["nilai_potensi"])), axis=1)

# -----------------------------
# 4. Tentukan kotak K-1 s.d. K-9
# -----------------------------
def get_box(x_grid, y_grid):
    mapping = {
        (1, 1): "K-1", (2, 1): "K-3", (3, 1): "K-6",
        (1, 2): "K-2", (2, 2): "K-5", (3, 2): "K-8",
        (1, 3): "K-4", (2, 3): "K-7", (3, 3): "K-9",
    }
    return mapping.get((x_grid, y_grid), "-")

df["kotak"] = df.apply(lambda row: get_box(row["x_grid"], row["y_grid"]), axis=1)

# -----------------------------
# 5. Scatter Plot dengan Plotly (nilai asli!)
# -----------------------------
st.subheader("📊 Scatter Plot 9-Box Grid")

# Warna berdasarkan kotak
color_map = {
    "K-1": "#d32f2f",  "K-2": "#f57c00",  "K-3": "#fbc02d",
    "K-4": "#388e3c",  "K-5": "#0288d1",  "K-6": "#7b1fa2",
    "K-7": "#00897b",  "K-8": "#1976d2",  "K-9": "#2e7d32",
}

df["color"] = df["kotak"].map(color_map)

# Buat scatter plot
fig = go.Figure()

# Tambahkan background kotak dengan warna
rectangles = [
    (0, potensi_threshold_low, 0, kinerja_threshold_low, "K-1", "#ffebee"),
    (potensi_threshold_low, potensi_threshold_high, 0, kinerja_threshold_low, "K-3", "#fff9c4"),
    (potensi_threshold_high, 100, 0, kinerja_threshold_low, "K-6", "#f3e5f5"),
    
    (0, potensi_threshold_low, kinerja_threshold_low, kinerja_threshold_high, "K-2", "#ffe0b2"),
    (potensi_threshold_low, potensi_threshold_high, kinerja_threshold_low, kinerja_threshold_high, "K-5", "#e1f5fe"),
    (potensi_threshold_high, 100, kinerja_threshold_low, kinerja_threshold_high, "K-8", "#e3f2fd"),
    
    (0, potensi_threshold_low, kinerja_threshold_high, 100, "K-4", "#e8f5e9"),
    (potensi_threshold_low, potensi_threshold_high, kinerja_threshold_high, 100, "K-7", "#e0f2f1"),
    (potensi_threshold_high, 100, kinerja_threshold_high, 100, "K-9", "#c8e6c9"),
]

for x0, x1, y0, y1, label, color in rectangles:
    fig.add_shape(
        type="rect",
        x0=x0, y0=y0, x1=x1, y1=y1,
        fillcolor=color,
        opacity=0.3,
        layer="below",
        line=dict(color="gray", width=1)
    )

# Tambahkan label kotak
kotak_positions = [
    (potensi_threshold_low/2, kinerja_threshold_low/2, "K-1"),
    (potensi_threshold_low/2, (kinerja_threshold_low+kinerja_threshold_high)/2, "K-2"),
    (potensi_threshold_low/2, (kinerja_threshold_high+100)/2, "K-4"),
    
    ((potensi_threshold_low+potensi_threshold_high)/2, kinerja_threshold_low/2, "K-3"),
    ((potensi_threshold_low+potensi_threshold_high)/2, (kinerja_threshold_low+kinerja_threshold_high)/2, "K-5"),
    ((potensi_threshold_low+potensi_threshold_high)/2, (kinerja_threshold_high+100)/2, "K-7"),
    
    ((potensi_threshold_high+100)/2, kinerja_threshold_low/2, "K-6"),
    ((potensi_threshold_high+100)/2, (kinerja_threshold_low+kinerja_threshold_high)/2, "K-8"),
    ((potensi_threshold_high+100)/2, (kinerja_threshold_high+100)/2, "K-9"),
]

for x, y, label in kotak_positions:
    fig.add_annotation(
        x=x, y=y,
        text=label,
        showarrow=False,
        font=dict(size=32, color="gray"),
        opacity=0.15
    )

# Plot scatter points dengan NILAI ASLI sebagai koordinat
fig.add_trace(go.Scatter(
    x=df["nilai_potensi"],  # Gunakan nilai asli!
    y=df["nilai_kinerja"],   # Gunakan nilai asli!
    mode='markers+text',
    marker=dict(
        size=12,
        color=df["color"],
        line=dict(width=2, color='white'),
        opacity=0.8
    ),
    text=df["nama"],
    textposition="top center",
    textfont=dict(size=9, color="black", family="Arial"),
    hovertemplate='<b>%{customdata[0]}</b><br>' +
                  'Nilai Kinerja: %{y}<br>' +
                  'Nilai Potensi: %{x}<br>' +
                  'Kategori Kinerja: %{customdata[1]}<br>' +
                  'Kategori Potensi: %{customdata[2]}<br>' +
                  'Kotak: %{customdata[3]}<extra></extra>',
    customdata=df[["nama", "kinerja", "potensi", "kotak"]].values,
    name=""
))

# Update layout
fig.update_layout(
    xaxis=dict(
        title="NILAI POTENSI/KOMPETENSI",
        range=[0, 100],
        showgrid=True,
        gridcolor='lightgray',
        dtick=10
    ),
    yaxis=dict(
        title="NILAI KINERJA",
        range=[0, 100],
        showgrid=True,
        gridcolor='lightgray',
        dtick=10
    ),
    height=650,
    showlegend=False,
    plot_bgcolor='white',
    hovermode='closest'
)

st.plotly_chart(fig, use_container_width=True)

# Info threshold
st.info(f"📌 **Threshold saat ini:** Kinerja (< {kinerja_threshold_low}: Bawah | {kinerja_threshold_low}-{kinerja_threshold_high-1}: Sesuai | ≥ {kinerja_threshold_high}: Atas) • Potensi (< {potensi_threshold_low}: Rendah | {potensi_threshold_low}-{potensi_threshold_high-1}: Menengah | ≥ {potensi_threshold_high}: Tinggi)")

# -----------------------------
# 6. Statistik per Kotak
# -----------------------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Distribusi Kandidat per Kotak")
    kotak_count = df["kotak"].value_counts().reindex(
        ["K-1", "K-2", "K-3", "K-4", "K-5", "K-6", "K-7", "K-8", "K-9"], 
        fill_value=0
    )
    st.bar_chart(kotak_count)

with col2:
    st.subheader("📋 Ringkasan per Kotak")
    for kotak in ["K-9", "K-8", "K-7", "K-6", "K-5", "K-4", "K-3", "K-2", "K-1"]:
        kandidat_list = df[df["kotak"] == kotak]["nama"].tolist()
        jumlah = len(kandidat_list)
        if jumlah > 0:
            st.markdown(f"**{kotak}**: {jumlah} orang - {', '.join(kandidat_list)}")

# -----------------------------
# 7. Ketentuan dan Data
# -----------------------------
col_rules, col_data = st.columns([1, 2])

with col_rules:
    st.subheader("📌 Ketentuan Penempatan")
    st.markdown("""
**K-9**: Promosi, suksesi nasional  
**K-7/K-8**: Suksesi instansi  
**K-5/K-6**: Bimbingan kerja  
**K-4**: Rotasi & pengembangan  
**K-2/K-3**: Bimbingan intensif  
**K-1**: Sesuai ketentuan
""")

with col_data:
    st.subheader("📊 Data Lengkap Kandidat")
    st.dataframe(
        df[["nama", "nilai_kinerja", "nilai_potensi", "kinerja", "potensi", "kotak"]].sort_values("kotak"),
        use_container_width=True,
        hide_index=True
    )