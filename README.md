# 🌱 Proactive Compliance & GHG Inventory Engine

## Overview
Project ini adalah prototipe **Sistem Manajemen Lingkungan Berbasis Data** yang dirancang untuk membantu perusahaan memantau emisi Gas Rumah Kaca (GRK) secara real-time.

Berbeda dengan kalkulator emisi standar, sistem ini dilengkapi dengan **Predictive Modelling** untuk memberikan peringatan dini (*Early Warning System*) sebelum emisi melampaui baku mutu regulasi.

## Key Features
1.  **GHG Inventory Dashboard:** Perhitungan otomatis Scope 1 & 2 berdasarkan faktor emisi yang dapat dikonfigurasi.
2.  **AI-Driven Forecasting:** Menggunakan algoritma Regresi Linear untuk memprediksi tren emisi 3 bulan ke depan berdasarkan pola historis.
3.  **Automated Compliance Reporting:** Sistem otomatis mendeteksi potensi pelanggaran baku mutu dan menyusun teks rekomendasi mitigasi secara dinamis.

## Tech Stack
* **Python:** Core logic & computation.
* **Streamlit:** Interactive web application framework.
* **Pandas & NumPy:** Data manipulation & linear regression modelling.
* **Plotly:** Interactive data visualization.

## How to Run
1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the application:
    ```bash
    streamlit run app.py
    ```

---
*Created as a Portfolio Project for Environmental Data Analyst Role.*