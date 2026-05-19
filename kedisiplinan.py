import streamlit as st
import pandas as pd
import mysql.connector
from datetime import datetime, timedelta

# Database connection configuration
db_config = {
    "host": "145.14.154.207",
    "user": "u454747069_qhrmilsp",
    "password": "374@Lsp374",
    "database": "u454747069_qhrmilsp"
}

def connect_db():
    try:
        conn = mysql.connector.connect(**db_config)
        return conn
    except mysql.connector.Error as e:
        st.error(f"Database connection error: {str(e)}")
        return None

def hitung_kedisiplinan():
    st.subheader("Perhitungan Kedisiplinan")
    
    st.markdown("""
    **Aturan Kedisiplinan:**
    - 1 Minggu mendapat **Rp 75,000**.
    - Jika ada status **Izin** atau **Terlambat** pada hari kerja (Senin-Jumat), maka minggu tersebut hangus.
    - Jika pada hari kerja **Jam Keluar** berisi `0` atau `00:00:00`, maka minggu tersebut hangus.
    - Hari Sabtu dan Minggu tidak dihitung.
    """)
    
    # Date inputs
    col1, col2 = st.columns(2)
    with col1:
        start_date = st.date_input("Tanggal Mulai", value=datetime(2026, 5, 4).date())
    with col2:
        end_date = st.date_input("Tanggal Selesai", value=datetime(2026, 5, 31).date())
        
    if start_date > end_date:
        st.error("Tanggal mulai tidak boleh lebih besar dari tanggal selesai.")
        return
        
    if st.button("Hitung Kedisiplinan"):
        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                query = """
                    SELECT p.username, k.nama_lengkap, p.tanggal, p.jam_masuk, p.jam_keluar, p.status
                    FROM presensi p
                    LEFT JOIN karyawan k ON p.username = k.username
                    WHERE p.tanggal BETWEEN %s AND %s
                """
                cursor.execute(query, (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
                data = cursor.fetchall()
                cursor.close()
                
                if not data:
                    st.info("Tidak ada data presensi untuk rentang tanggal tersebut.")
                    return
                    
                df = pd.DataFrame(data)
                
                # Convert tanggal to datetime
                df['tanggal'] = pd.to_datetime(df['tanggal'])
                
                # Filter out Saturday (5) and Sunday (6)
                # weekday(): Monday=0, Sunday=6
                df = df[df['tanggal'].dt.weekday < 5]
                
                # Add week and year column for grouping
                df['week'] = df['tanggal'].dt.isocalendar().week
                df['year'] = df['tanggal'].dt.isocalendar().year
                
                results = []
                
                # Group by username, year, week
                for (username, year, week), group in df.groupby(['username', 'year', 'week']):
                    nama_lengkap = group['nama_lengkap'].iloc[0] if 'nama_lengkap' in group.columns and not pd.isna(group['nama_lengkap'].iloc[0]) else "Unknown"
                    
                    # Check status "izin" or "terlambat"
                    has_izin_or_terlambat = group['status'].str.lower().isin(['izin', 'terlambat']).any()
                    
                    # Check jam_keluar is "0" or "00:00:00" or "0:00:00"
                    invalid_jam_keluar = ['0', '00:00:00', '0:00:00']
                    has_invalid_keluar = group['jam_keluar'].astype(str).isin(invalid_jam_keluar).any()
                    
                    is_disciplined = not (has_izin_or_terlambat or has_invalid_keluar)
                    
                    reward = 75000 if is_disciplined else 0
                    
                    results.append({
                        "Username": username,
                        "Nama Lengkap": nama_lengkap,
                        "Tahun": year,
                        "Minggu Ke": week,
                        "Ada Izin/Terlambat": "Ya" if has_izin_or_terlambat else "Tidak",
                        "Ada Jam Keluar 0": "Ya" if has_invalid_keluar else "Tidak",
                        "Status": "Mendapat" if is_disciplined else "Hangus",
                        "Reward": reward
                    })
                    
                res_df = pd.DataFrame(results)
                
                if not res_df.empty:
                    # Display summary per user
                    summary = res_df.groupby(['Username', 'Nama Lengkap'])['Reward'].sum().reset_index()
                    summary.rename(columns={'Reward': 'Total Reward'}, inplace=True)
                    
                    st.subheader("Ringkasan Reward Kedisiplinan")
                    st.dataframe(summary)
                    
                    st.subheader("Detail Mingguan")
                    st.dataframe(res_df)
                else:
                    st.info("Tidak ada data yang dapat dihitung setelah filter.")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
            finally:
                conn.close()
        else:
            st.warning("Tidak dapat terhubung ke database.")
