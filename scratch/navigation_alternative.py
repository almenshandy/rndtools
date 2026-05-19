import streamlit as st
from streamlit_option_menu import option_menu

st.set_page_config(page_title="RnD Tools - Horizontal Menu", layout="wide")

# Alternative 1: Horizontal Option Menu
pilih_menu = option_menu(
    menu_title=None, # Hide menu title
    options=['Presensi', 'Checklock', 'Kurs', 'Memo Internal'], 
    icons=['calendar-check', 'lock', 'currency-dollar', 'file-earmark-text'], 
    menu_icon="cast", 
    default_index=0, 
    orientation="horizontal",
)

if pilih_menu == 'Presensi':
    st.title("Halaman Presensi")
    st.write("Konten presensi di sini...")

if pilih_menu == 'Checklock':
    st.title("Halaman Checklock")
    st.write("Konten checklock di sini...")

# Alternative 2: Tabs
st.divider()
st.subheader("Alternative 2: Tabs")
tab1, tab2 = st.tabs(["📅 Presensi", "🔒 Checklock"])
with tab1:
    st.write("Isi Presensi")
with tab2:
    st.write("Isi Checklock")
