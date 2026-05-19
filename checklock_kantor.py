# import streamlit as st
# import pandas as pd
# import mysql.connector
# from datetime import datetime
# import uuid

# # Streamlit app configuration
# # st.set_page_config(page_title="Attendance Management", page_icon="📅", layout="centered")

# # Title of the app
# # st.title("Attendance Management System")

# # Database connection configuration (replace with your actual details)
# db_config = {
#     "host": "145.14.154.207",  # Replace with your database host
#     "user": "u454747069_qhrmilsp",  # Replace with your database username
#     "password": "374@Lsp374",  # Replace with your database password
#     "database": "u454747069_qhrmilsp"  # Replace with your database name
# }

# # Function to connect to the database
# def connect_db():
#     try:
#         conn = mysql.connector.connect(**db_config)
#         return conn
#     except mysql.connector.Error as e:
#         st.error(f"Database connection error: {str(e)}")
#         return None


# def check_lock():
#     # Placeholder function for check lock functionality
#     st.subheader("Check Lock Kantor")
#     # Input fields
#     username = st.text_input("Username", placeholder="Enter username (e.g., 06100023)")
#     tanggal = st.date_input("Date", value=datetime.now())

#     # Button to submit data
#     if st.button("Submit"):
#         # Check if current server time is after 17:00
#         current_time = datetime.now().time()
#         if current_time.hour < 17:
#             st.error(f"Submit tidak diizinkan sebelum jam 17:00. Waktu server saat ini: {current_time.strftime('%H:%M:%S')}")
#             return
        
#         if username and tanggal:
#             # Format the date to match SQL query format (YYYY-MM-DD)
#             tanggal_str = tanggal.strftime("%Y-%m-%d")
            
#             # Connect to the database
#             conn = connect_db()
#             if conn:
#                 try:
#                     cursor = conn.cursor(dictionary=True)
                    
#                     # Query to fetch attendance data
#                     query = "SELECT * FROM presensi WHERE username=%s AND tanggal=%s"
#                     cursor.execute(query, (username, tanggal_str))
#                     result = cursor.fetchall()
                    
#                     if result:
#                         # Display the result
#                         df = pd.DataFrame(result)
#                         st.success("Data retrieved successfully!")
#                         st.dataframe(df)
                        
#                         # Check if jam_keluar is already set (ignore 00:00:00)
#                         jam_keluar = result[0]['jam_keluar']
#                         if jam_keluar is not None and str(jam_keluar) != '' and str(jam_keluar) != '00:00:00' and str(jam_keluar) != '0:00:00':
#                             st.warning(f"Jam keluar sudah tercatat: {jam_keluar}")
#                         else:
#                             # Update jam_keluar with current server time
#                             jam_pulang_str = datetime.now().time().strftime("%H:%M:%S")
#                             update_query = """
#                                 UPDATE presensi 
#                                 SET jam_keluar=%s 
#                                 WHERE username=%s AND tanggal=%s
#                             """
#                             cursor.execute(update_query, (jam_pulang_str, username, tanggal_str))
#                             conn.commit()
#                             st.success(f"Updated jam_keluar to {jam_pulang_str} for username {username} on {tanggal_str}")
#                     else:
#                         st.warning("No data found for the given username and date.")
                    
#                     cursor.close()
#                 except mysql.connector.Error as e:
#                     st.error(f"Database error: {str(e)}")
#                 finally:
#                     conn.close()
#         else:
#             st.warning("Please fill in username and date fields.")

#     # Instructions for running the app
#     st.markdown("""
#     ### Instruksi
#     1. Input username (e.g., 06100023).
#     2. Pilih tanggal hari ini.
#     3. Klik 'Submit' setelah pukul 17:00 untuk mengambil dan memperbarui data kehadiran.
#     4. Jam keluar akan otomatis diset ke waktu server saat ini.
#     """)


import streamlit as st
import pandas as pd
import mysql.connector
from datetime import datetime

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

def check_lock():
    st.subheader("Check Lock Kantor")
    username = st.text_input("Username", placeholder="Enter username (e.g., 06100023)")
    tanggal = st.date_input("Date", value=datetime.now())

    if st.button("Submit"):
        current_time = datetime.now().time()
        if current_time.hour < 16:
            st.error(f"Submit tidak diizinkan sebelum jam 16:00. Waktu server saat ini: {current_time.strftime('%H:%M:%S')}")
            return
        
        if username and tanggal:
            tanggal_str = tanggal.strftime("%Y-%m-%d")
            conn = connect_db()
            if conn:
                try:
                    cursor = conn.cursor(dictionary=True)
                    query = "SELECT * FROM presensi WHERE username=%s AND tanggal=%s"
                    cursor.execute(query, (username, tanggal_str))
                    result = cursor.fetchall()
                    
                    if result:
                        df = pd.DataFrame(result)
                        st.success("Data retrieved successfully!")
                        st.dataframe(df)
                        
                        jam_keluar = result[0]['jam_keluar']
                        if jam_keluar is not None and str(jam_keluar) != '' and str(jam_keluar) != '00:00:00' and str(jam_keluar) != '0:00:00':
                            st.warning(f"Jam keluar sudah tercatat: {jam_keluar}")
                        else:
                            jam_pulang_str = datetime.now().time().strftime("%H:%M:%S")
                            update_query = """
                                UPDATE presensi 
                                SET jam_keluar=%s 
                                WHERE username=%s AND tanggal=%s
                            """
                            cursor.execute(update_query, (jam_pulang_str, username, tanggal_str))
                            conn.commit()
                            st.success(f"Updated jam_keluar to {jam_pulang_str} for username {username} on {tanggal_str}")
                    else:
                        st.warning("No data found for the given username and date.")
                    cursor.close()
                except mysql.connector.Error as e:
                    st.error(f"Database error: {str(e)}")
                finally:
                    conn.close()
        else:
            st.warning("Please fill in username and date fields.")

    with st.expander("Lihat Data Jam Keluar Hari Tertentu"):
        pilih_tanggal = st.date_input(
            'Pilih tanggal rekap jam keluar', 
            value=datetime.now().date(),
            key="rekap_keluar"
        )

        conn = connect_db()
        if conn:
            try:
                cursor = conn.cursor()

                query = """
                    SELECT p.username, k.nama_lengkap, p.jam_masuk, p.jam_keluar, p.status
                    FROM presensi p
                    LEFT JOIN karyawan k ON p.username = k.username
                    WHERE p.tanggal = %s
                    ORDER BY p.jam_keluar ASC
                """
                cursor.execute(query, (pilih_tanggal.strftime('%Y-%m-%d'),))
                data = cursor.fetchall()

                # Format jam_masuk and jam_keluar as HH:MM (string)
                data2 = []
                for row in data:
                    jam_masuk = row[2]
                    jam_keluar = row[3]
                    
                    # jam_masuk
                    if isinstance(jam_masuk, datetime):
                        jam_masuk_str = jam_masuk.strftime('%H:%M:%S')
                    else:
                        try:
                            jam_dt = datetime.strptime(str(jam_masuk), "%H:%M:%S")
                            jam_masuk_str = jam_dt.strftime('%H:%M:%S')
                        except:
                            jam_masuk_str = str(jam_masuk)
                    
                    # jam_keluar
                    if isinstance(jam_keluar, datetime):
                        jam_keluar_str = jam_keluar.strftime('%H:%M:%S')
                    else:
                        try:
                            jam_dt = datetime.strptime(str(jam_keluar), "%H:%M:%S")
                            jam_keluar_str = jam_dt.strftime('%H:%M:%S') if str(jam_keluar) not in ['0:00:00', '00:00:00', '', None] else ""
                        except:
                            jam_keluar_str = str(jam_keluar) if str(jam_keluar) not in ['0:00:00', '00:00:00', '', None] else ""
                    
                    data2.append( (row[0], row[1], jam_masuk_str, jam_keluar_str, row[4]) )

                df = pd.DataFrame(data2, columns=["Username", "Nama Lengkap", "Jam Masuk", "Jam Keluar", "Status"])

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

    # Instructions for running the app
    st.markdown("""
    ### Instruksi
    1. Input username (e.g., 06100023).
    2. Pilih tanggal hari ini.
    3. Klik 'Submit' setelah pukul 17:00 untuk mengambil dan memperbarui data kehadiran.
    4. Jam keluar akan otomatis diset ke waktu server saat ini.
    """)


# def show_keluar_table():
#     st.subheader("Rekap Jam Keluar Harian")
    

if __name__ == "__main__":
    check_lock()
    # show_keluar_table()
