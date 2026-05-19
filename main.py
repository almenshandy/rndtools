# Import functions from another file
from checklock_kantor import *
from currency import *
from swap_mmpi2 import *
from presensi_kantor import *
# Import functions from the streamlit library
import streamlit as st
from streamlit_option_menu import option_menu

st.set_page_config(
    page_title="RnD Tools",
    page_icon="📝",
    layout="wide"
)

# Create a horizontal menu at the top
pilih_menu = option_menu(
    menu_title=None, 
    options=['Presensi', 'Checklock'], 
    icons=['calendar-check', 'lock'], 
    menu_icon="cast", 
    default_index=0, 
    orientation="horizontal",
    styles={
        "container": {"padding": "5px!important", "background-color": "#262730"},
        "icon": {"color": "#ff9f43", "font-size": "18px"}, 
        "nav-link": {"font-size": "16px", "text-align": "left", "margin":"0px", "--hover-color": "#333", "color": "white"},
        "nav-link-selected": {"background-color": "#4b7bec"},
    }
)

# Check the selected menu option and display the corresponding content
if pilih_menu == 'Presensi':
    insert_presensi()

if pilih_menu == 'Checklock':
    check_lock()

# if pilih_menu == 'Kurs':
#     currency_converter()

# if pilih_menu == 'Memo Internal':
#     memo_internal()
# if pilih_menu == 'SWAP PDF MMPI-2':
#     swap_mmpi2()



# if pilih_menu == 'PPT to Image':
#     ppt_to_img()


# Hide the old footer and create a new footer
hide_footer = """
        <style>
            footer {visibility: hidden;}
            footer:before {
                    visibility: visible; 
                    content: '@almenshandy';
                    text-align: center;
                    display: block;
                        }
            header {visibility: hidden;}
        </style>
        """
st.markdown(hide_footer, unsafe_allow_html=True)