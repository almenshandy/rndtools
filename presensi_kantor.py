import streamlit as st
import mysql.connector
from datetime import datetime, time
import pandas as pd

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

def insert_presensi():
    st.subheader("Presensi Masuk Kantor")
    
    # Display current date and time in styled cards
    sekarang = datetime.now()
    tanggal_sekarang = sekarang.date().strftime("%Y-%m-%d")
    jam_sekarang = sekarang.time()
    
    col_info1, col_info2 = st.columns(2)
    with col_info1:
        st.markdown(f"""
            <div style="background-color: #262730; padding: 15px; border-radius: 10px; border-left: 5px solid #4b7bec; margin-bottom: 20px;">
                <p style="margin: 0; font-size: 12px; color: #808495; text-transform: uppercase; letter-spacing: 1px;">Tanggal Hari Ini</p>
                <h3 style="margin: 0; color: white;">📅 {tanggal_sekarang}</h3>
            </div>
            """, unsafe_allow_html=True)
    with col_info2:
        st.markdown(f"""
            <div style="background-color: #262730; padding: 15px; border-radius: 10px; border-left: 5px solid #ff9f43; margin-bottom: 20px;">
                <p style="margin: 0; font-size: 12px; color: #808495; text-transform: uppercase; letter-spacing: 1px;">Waktu Sekarang</p>
                <h3 style="margin: 0; color: white;">⏰ {jam_sekarang.strftime('%H:%M:%S')}</h3>
            </div>
            """, unsafe_allow_html=True)
    
    username = st.text_input("Username", placeholder="Masukkan username (contoh: 06100023)")
    
    if st.button("Presensi Masuk"):
        if username:
            # Check: sudah lewat jam 12.00?
            batas_presensi = time(12, 0, 0)  # Jam 12:00:00
            if jam_sekarang > batas_presensi:
                st.error("❌ Presensi ditutup! Tidak dapat melakukan presensi setelah jam 12:00")
                st.warning("Silakan hubungi HRD untuk penanganan lebih lanjut.")
                return
            
            tanggal_hari_ini = sekarang.date().strftime("%Y-%m-%d")
            jam_masuk = jam_sekarang.strftime("%H:%M:%S")
            
            conn = connect_db()
            if conn:
                try:
                    cursor = conn.cursor()
                    
                    # Check if user already has attendance for today
                    check_query = "SELECT * FROM presensi WHERE username=%s AND tanggal=%s"
                    cursor.execute(check_query, (username, tanggal_hari_ini))
                    existing_record = cursor.fetchone()
                    
                    if existing_record:
                        # Sudah ada, cek status
                        status_lama = existing_record[6]  # Kolom status
                        jam_masuk_lama = existing_record[3]  # Kolom jam_masuk
                        
                        # Cek status izin
                        # if status_lama.lower() in ['izin', 'ijin']:
                        #     batas_jam_8 = time(8, 0, 0)
                        #     if jam_sekarang > batas_jam_8 and jam_sekarang <= batas_presensi:
                        #         st.info(f"ℹ️ Username {username} memiliki status IZIN hari ini")
                        #         st.info(f"Status izin tetap dipertahankan (tidak berubah)")
                        #         st.info(f"Tanggal: {tanggal_hari_ini}")
                        #         st.info(f"Status: {status_lama}")

                        if status_lama.lower() in ['izin', 'ijin']:
                            batas_jam_8 = time(8, 0, 0)
                            if jam_sekarang > batas_jam_8 and jam_sekarang <= batas_presensi:
                                update_query = "UPDATE presensi SET jam_masuk=%s WHERE username=%s AND tanggal=%s"
                                cursor.execute(update_query, (jam_masuk, username, tanggal_hari_ini))
                                conn.commit()
                                st.success(f"Jam masuk berhasil dicatat (IZIN tetap dipertahankan)")
                                st.markdown(f"""
                                    <div style="background-color: #1e2130; padding: 20px; border-radius: 10px; border: 1px solid #4b7bec;">
                                        <h4 style="margin-top: 0; color: #4b7bec;">ℹ️ Detail Presensi (IZIN)</h4>
                                        <p style="margin: 5px 0; color: white;"><b>Tanggal:</b> {tanggal_hari_ini}</p>
                                        <p style="margin: 5px 0; color: white;"><b>Jam Masuk:</b> {jam_masuk}</p>
                                        <p style="margin: 5px 0; color: white;"><b>Status:</b> <span style="color: #ff9f43; font-weight: bold;">{status_lama}</span></p>
                                    </div>
                                """, unsafe_allow_html=True)
                            else:
                                st.warning(f"Username {username} sudah terdaftar dengan status IZIN pada {tanggal_hari_ini}")
                        else:
                            st.warning(f"Username {username} sudah melakukan presensi hari ini pada {tanggal_hari_ini}, pukul {jam_masuk_lama}, Status: {status_lama}")
                    
                    else:
                        # Belum ada record, insert baru
                        batas_jam_8 = time(8, 0, 0)  # Jam 08:00:00
                        if jam_sekarang <= batas_jam_8:
                            status = "presensi"
                            status_icon = "✅"
                            color_status = "#02ab21"
                        else:
                            status = "terlambat"
                            status_icon = "⚠️"
                            color_status = "#ff9f43"
                        
                        insert_query = """
                            INSERT INTO presensi (username, tanggal, jam_masuk, status) 
                            VALUES (%s, %s, %s, %s)
                        """
                        cursor.execute(insert_query, (username, tanggal_hari_ini, jam_masuk, status))
                        conn.commit()
                        
                        st.success(f"{status_icon} Presensi berhasil dicatat!")
                        st.markdown(f"""
                            <div style="background-color: #1e2130; padding: 20px; border-radius: 10px; border: 1px solid {color_status};">
                                <h4 style="margin-top: 0; color: {color_status};">{status_icon} Hasil Konfirmasi</h4>
                                <table style="width: 100%; border-collapse: collapse;">
                                    <tr><td style="padding: 5px 0; color: #808495;">Username</td><td style="padding: 5px 0; color: white;">: <b>{username}</b></td></tr>
                                    <tr><td style="padding: 5px 0; color: #808495;">Tanggal</td><td style="padding: 5px 0; color: white;">: {tanggal_hari_ini}</td></tr>
                                    <tr><td style="padding: 5px 0; color: #808495;">Jam Masuk</td><td style="padding: 5px 0; color: white;">: {jam_masuk}</td></tr>
                                    <tr><td style="padding: 5px 0; font-weight: bold; color: {color_status};">Status</td><td style="padding: 5px 0; font-weight: bold; color: {color_status};">: {status.upper()}</td></tr>
                                </table>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        if status == "terlambat":
                            selisih_menit = (jam_sekarang.hour * 60 + jam_sekarang.minute) - (batas_jam_8.hour * 60 + batas_jam_8.minute)
                            st.warning(f"⏰ Anda terlambat {selisih_menit} menit")
                    
                    cursor.close()
                except mysql.connector.Error as e:
                    st.error(f"Database error: {str(e)}")
                finally:
                    conn.close()
        else:
            st.warning("Silakan masukkan username terlebih dahulu.")

    with st.expander("Lihat Data Presensi Hari Tertentu"):
        pilih_tanggal = st.date_input(
            'Pilih tanggal', 
            value=datetime.now().date()
        )

        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor()

                # Query JOIN ke tabel karyawan, jam_masuk dipastikan diambil sebagai string
                query = """
                    SELECT p.username, k.nama_lengkap, p.jam_masuk, p.status
                    FROM presensi p
                    LEFT JOIN karyawan k ON p.username = k.username
                    WHERE p.tanggal = %s
                    ORDER BY p.jam_masuk ASC
                """
                cursor.execute(query, (pilih_tanggal.strftime('%Y-%m-%d'),))
                data = cursor.fetchall()
                # Pastikan jam_masuk diformat 'HH:MM' sebelum tampil di DataFrame
                data2 = []
                for row in data:
                    jam_masuk = row[2]
                    if isinstance(jam_masuk, datetime):
                        jam_masuk_str = jam_masuk.strftime('%H:%M:%S')
                    else:
                        try:
                            jam_dt = datetime.strptime(str(jam_masuk), "%H:%M:%S")
                            jam_masuk_str = jam_dt.strftime('%H:%M:%S')
                        except:
                            jam_masuk_str = str(jam_masuk)
                    data2.append( (row[0], row[1], jam_masuk_str, row[3]) )

                df = pd.DataFrame(data2, columns=["Username", "Nama Lengkap", "Jam Masuk", "Status"])

                if not df.empty:
                    st.dataframe(df)
                else:
                    st.info("Tidak ada data presensi untuk tanggal tersebut.")

                cursor.close()
            except mysql.connector.Error as e:
                st.error(f"Database error: {str(e)}")
            finally:
                conn.close()
        else:
            st.warning("Tidak dapat terhubung ke database.")

    # Info box dengan aturan baru
    st.markdown("---")
    st.markdown("### 📋 Aturan Presensi")
    st.markdown("""
    **Ketentuan Status:**
    - ✅ **Presensi**: Masuk sebelum atau tepat jam 08:00
    - ⚠️ **Terlambat**: Masuk setelah jam 08:00
    - 🚫 **Presensi Ditutup**: Setelah jam 12:00 (tidak bisa presensi)
    
    **Ketentuan Khusus Izin:**
    - Jika sudah ada status **IZIN** hari ini
    - Dan melakukan presensi antara jam 08:00 - 12:00
    - Maka status **IZIN tetap dipertahankan** (tidak berubah)
    
    **Petunjuk Penggunaan:**
    1. Pastikan waktu sistem Anda sudah benar
    2. Masukkan username Anda (8 digit)
    3. Klik tombol 'Presensi Masuk'
    4. Status akan otomatis ditentukan berdasarkan waktu masuk
    """)    

if __name__ == "__main__":  
    insert_presensi()
    # show_presensi_table()
