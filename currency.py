import streamlit as st
import requests
import json
from datetime import datetime
import pytz

# API Key (ganti dengan API Key asli Anda)
API_KEY = 'f023916c26b5046256e52450'

# Fungsi untuk mendapatkan data kurs dari ExchangeRate-API
def get_exchange_rates(base_currency):
    url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/{base_currency}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        if data["result"] == "success":
            return data["conversion_rates"]
        else:
            st.error("Gagal mengambil data kurs. Periksa API key atau koneksi internet.")
            return None
    else:
        st.error("Gagal terhubung ke API. Kode status: " + str(response.status_code))
        return None

def currency_converter():
    # Konfigurasi halaman Streamlit
    st.title("Konverter Kurs Mata Uang Dunia (Real-Time)")
    st.markdown("Aplikasi ini menggunakan data kurs real-time dari ExchangeRate-API.")

    # Daftar mata uang sesuai saran
    currencies = ["IDR", "USD", "EUR", "GBP", "JPY", "KRW", "AUD", "SGD", "MYR"]

    # Input pengguna
    col1, col2 = st.columns(2)
    with col1:
        base_currency = st.selectbox("Pilih Mata Uang Asal:", currencies)
    with col2:
        target_currency = st.selectbox("Pilih Mata Uang Tujuan:", currencies)

    amount = st.number_input("Masukkan Jumlah:", min_value=0.00001, value=100.00000, step=0.00001, format="%.5f")

    # Tombol untuk melakukan konversi
    if st.button("Konversi"):
        rates = get_exchange_rates(base_currency)
        if rates and target_currency in rates:
            converted_amount = amount * rates[target_currency]
            st.success(f"{amount:,.5f} {base_currency} = {converted_amount:,.2f} {target_currency}")
            st.info(f"Kurs 1 {base_currency} = {rates[target_currency]:,.2f} {target_currency}")
            # Menampilkan waktu pembaruan dalam WIB
            wib = pytz.timezone('Asia/Jakarta')
            current_time = datetime.now(wib)
            formatted_time = current_time.strftime("%A, %d %B %Y, %H:%M WIB")
            st.write(f"Diperbarui pada: {formatted_time}")
        else:
            st.error("Gagal melakukan konversi. Pastikan mata uang valid dan API key benar.")

# Jalankan fungsi utama
if __name__ == "__main__":
    currency_converter()