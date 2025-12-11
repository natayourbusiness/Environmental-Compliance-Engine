import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Proactive Compliance Engine", layout="wide")

# --- DATABASE FAKTOR EMISI ---
EMISSION_FACTORS = {
    "Solar (Industri)": {"factor": 2.68, "unit": "kgCO2e/Liter", "scope": "Scope 1", "limit": 50000}, # Limit contoh
    "Batubara": {"factor": 2400.0, "unit": "kgCO2e/Ton", "scope": "Scope 1", "limit": 100000},
    "Listrik (Grid)": {"factor": 0.87, "unit": "kgCO2e/kWh", "scope": "Scope 2", "limit": 20000}
}

# --- FUNGSI SIMULASI DATA HISTORIS & PREDIKSI (THE MODELLING PART) ---
def generate_and_predict(base_value, months_back=12, months_forward=3):
    """
    Fungsi ini mensimulasikan data masa lalu berdasarkan input user,
    lalu menggunakan Linear Regression (Math) untuk memprediksi masa depan.
    """
    # 1. Generate Data Historis (Simulasi variasi acak)
    history = []
    current_date = datetime.now()
    
    # Membuat tren naik sedikit (seolah-olah produksi meningkat)
    trend_factor = 1.02 
    
    for i in range(months_back, 0, -1):
        date = current_date - timedelta(days=30*i)
        # Random noise +/- 10%
        noise = np.random.uniform(0.9, 1.1) 
        # Nilai historis (makin ke belakang makin kecil)
        simulated_val = base_value * (trend_factor ** (-i)) * noise
        history.append({"Date": date, "Value": simulated_val, "Type": "Historical"})
    
    # Tambahkan data bulan ini (Input User)
    history.append({"Date": current_date, "Value": base_value, "Type": "Actual"})
    
    # 2. Algoritma Prediksi (Simple Linear Regression)
    # Kita pakai numpy untuk mencari slope (kemiringan) tren
    df_hist = pd.DataFrame(history)
    df_hist['Time_Index'] = range(len(df_hist))
    
    # Fit Linear Model (y = mx + c)
    if len(df_hist) > 1:
        coefficients = np.polyfit(df_hist['Time_Index'], df_hist['Value'], 1)
        polynomial = np.poly1d(coefficients)
        
        # Prediksi ke depan
        predictions = []
        last_index = df_hist['Time_Index'].max()
        for i in range(1, months_forward + 1):
            future_date = current_date + timedelta(days=30*i)
            future_val = polynomial(last_index + i)
            predictions.append({"Date": future_date, "Value": future_val, "Type": "Prediction"})
        
        # Gabungkan data
        full_data = pd.concat([df_hist, pd.DataFrame(predictions)], ignore_index=True)
        return full_data, coefficients[0] # Return data & Slope (Tren)
    else:
        return df_hist, 0

# --- UI UTAMA ---
st.title("🛡️ Proactive Compliance & GHG Engine")
st.markdown("Sistem pemantauan emisi terintegrasi dengan **Prediksi Tren** dan **Otomatisasi Laporan**.")

# --- SIDEBAR ---
st.sidebar.header("📝 Input Data Bulan Ini")
user_inputs = {}
for source, details in EMISSION_FACTORS.items():
    val = st.sidebar.number_input(f"{source} ({details['unit']})", min_value=0.0, value=1000.0)
    user_inputs[source] = val

calculate = st.sidebar.button("Jalankan Analisis & Prediksi")

# --- MAIN LOGIC ---
if calculate:
    # TAB UTAMA
    tab1, tab2, tab3 = st.tabs(["📊 Inventarisasi Saat Ini", "🔮 Prediksi & Peringatan Dini", "📄 Laporan Otomatis"])
    
    # --- TAB 1: EXISTING FUNCTION (INVENTARISASI) ---
    with tab1:
        total_emisi = 0
        results = []
        for source, amount in user_inputs.items():
            emission = amount * EMISSION_FACTORS[source]['factor']
            total_emisi += emission
            results.append({"Sumber": source, "Emisi": emission})
        
        col_a, col_b = st.columns(2)
        col_a.metric("Total Emisi Bulan Ini", f"{total_emisi:,.2f} kgCO2e")
        
        df_res = pd.DataFrame(results)
        fig = px.bar(df_res, x='Sumber', y='Emisi', color='Sumber', title="Beban Emisi Aktual")
        st.plotly_chart(fig, use_container_width=True)

    # --- TAB 2: THE "AI" & FORECASTING PART ---
    with tab2:
        st.subheader("Simulasi Tren & Prediksi 3 Bulan Ke Depan")
        st.info("Grafik di bawah menggunakan **Linear Regression** untuk memproyeksikan emisi berdasarkan input historis tersimulasi.")
        
        # Pilih sumber untuk diprediksi
        selected_source = st.selectbox("Pilih Parameter untuk Diprediksi:", list(user_inputs.keys()))
        
        # Jalankan Fungsi Prediksi
        input_val = user_inputs[selected_source]
        factor = EMISSION_FACTORS[selected_source]['factor']
        emission_val = input_val * factor
        
        # Ambang Batas (Simulasi Baku Mutu)
        threshold = EMISSION_FACTORS[selected_source]['limit']
        
        # Get Data
        df_forecast, trend_slope = generate_and_predict(emission_val)
        
        # Visualisasi Advanced (Gabungan History & Prediction)
        fig_pred = go.Figure()
        
        # Plot Historical (Garis Solid)
        hist_data = df_forecast[df_forecast['Type'] != 'Prediction']
        fig_pred.add_trace(go.Scatter(x=hist_data['Date'], y=hist_data['Value'], 
                                      mode='lines+markers', name='Data Historis',
                                      line=dict(color='blue')))
        
        # Plot Prediction (Garis Putus-putus)
        pred_data = df_forecast[df_forecast['Type'] == 'Prediction']
        fig_pred.add_trace(go.Scatter(x=pred_data['Date'], y=pred_data['Value'], 
                                      mode='lines+markers', name='AI Prediction',
                                      line=dict(color='orange', dash='dot')))
        
        # Plot Threshold (Garis Merah Bahaya)
        fig_pred.add_hline(y=threshold, line_dash="dash", line_color="red", annotation_text="Baku Mutu / Cap Limit")
        
        st.plotly_chart(fig_pred, use_container_width=True)
        
        # Analisis Tren
        if trend_slope > 0:
            st.warning(f"📈 **Tren Terdeteksi:** Emisi {selected_source} mengalami tren KENAIKAN sebesar rata-rata {trend_slope:.2f} kgCO2e/bulan.")
        else:
            st.success(f"📉 **Tren Terdeteksi:** Emisi {selected_source} stabil atau menurun.")

    # --- TAB 3: THE "AUTOMATED REPORTING" PART ---
    with tab3:
        st.subheader("📑 Generator Laporan Strategis")
        
        # Logika Compliance Check
        max_predicted_value = pred_data['Value'].max()
        report_status = "AMAN"
        recommendation_text = ""
        
        if max_predicted_value > threshold:
            report_status = "BAHAYA (DANGER)"
            recommendation_text = (
                f"Sistem mendeteksi prediksi emisi {selected_source} akan melampaui batas kepatuhan "
                f"sebesar {(max_predicted_value - threshold):,.2f} kgCO2e dalam 3 bulan ke depan. "
                "DIREKOMENDASIKAN: Segera lakukan efisiensi energi atau pembelian kredit karbon (offset) bulan ini."
            )
            color_box = "error" # Merah
        else:
            report_status = "PATUH (COMPLIANT)"
            recommendation_text = (
                f"Prediksi emisi {selected_source} masih berada di bawah ambang batas aman. "
                "Pertahankan efisiensi operasional saat ini."
            )
            color_box = "success" # Hijau

        # Tampilan Laporan di Layar
        with st.container(border=True):
            st.markdown(f"### LAPORAN STATUS KEPATUHAN")
            st.markdown(f"**Tanggal Generate:** {datetime.now().strftime('%Y-%m-%d')}")
            st.markdown(f"**Status Prediksi:** :{color_box}[{report_status}]")
            st.markdown("---")
            st.markdown("**Analisis AI:**")
            st.write(recommendation_text)
            st.markdown("---")
            st.caption("Dokumen ini digenerate secara otomatis oleh Proactive Compliance Engine.")

        # Simulasi Download CSV Laporan
        report_data = {
            "Parameter": selected_source,
            "Current_Emission": emission_val,
            "Max_Predicted_Emission": max_predicted_value,
            "Limit": threshold,
            "Status": report_status,
            "Action_Item": recommendation_text
        }
        df_report = pd.DataFrame([report_data])
        
        csv = df_report.to_csv(index=False).encode('utf-8')
        st.download_button(
            "⬇️ Download Laporan Resmi (CSV)",
            csv,
            "Laporan_Strategis_Mitigasi.csv",
            "text/csv"
        )