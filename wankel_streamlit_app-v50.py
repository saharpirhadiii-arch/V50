import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

st.set_page_config(
    page_title="شبیه‌ساز جامع ترمودینامیکی موتور ونکل مزدا RX-8",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown('''
<style>
    html, body, [class*="css"] { font-family: 'Tahoma', 'Vazir', sans-serif; direction: rtl; text-align: right; }
    .main-title { background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%); color: white; padding: 22px; border-radius: 12px; text-align: center; margin-bottom: 25px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
    .metric-card { background-color: #f8f9fa; border-right: 5px solid #2a5298; padding: 15px; border-radius: 8px; margin-bottom: 15px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
    .metric-card-turbo { background-color: #f4fbf7; border-right: 5px solid #2b8a3e; padding: 15px; border-radius: 8px; margin-bottom: 15px; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
    .section-header { color: #1e3c72; border-bottom: 2px solid #e0e0e0; padding-bottom: 8px; margin-top: 20px; margin-bottom: 15px; font-weight: bold; }
</style>
''', unsafe_allow_html=True)

st.markdown('''
<div class="main-title">
    <h1 style="margin:0; font-size:26px;">🔥 سامانه جامع شبیه‌سازی و تحلیل ترمودینامیکی موتور ونکل (Mazda RX-8 13B-MSP)</h1>
    <p style="margin-top:8px; margin-bottom:0px; opacity: 0.95; font-size:15px;">نسخه ۵۰ نهایی | تحلیل تفکیک‌شده و گرافیکی موتور پایه تنفس طبیعی و موتور ارتقاءیافته پرخوران دو مرحله‌ای</p>
</div>
''', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# DATASETS
# -----------------------------------------------------------------------------
na_dyno_data = pd.DataFrame({
    'ردیف': list(range(1, 14)),
    'تراتل (%)': [10, 20, 30, 40, 70, 70, 99, 99, 99, 99, 99, 99, 80],
    'دور موتور (RPM)': [2520, 3360, 5320, 5320, 5320, 5600, 5600, 5740, 5880, 6020, 6160, 6300, 5600],
    'فشار منیفولد MAP (mbar)': [470, 614, 613, 729, 808, 801, 807, 805, 800, 800, 795, 795, 805],
    'توان ترمزی (hp)': [10, 40, 80, 108, 125, 130, 138, 140, 141, 143, 143, 144, 125],
    'توان خالص (kW)': [7.5, 29.8, 59.7, 80.5, 93.2, 96.9, 102.9, 104.4, 105.1, 106.6, 106.6, 107.4, 93.2],
    'گشتاور (N.m)': [28.3, 84.8, 107.1, 144.6, 167.3, 165.3, 175.5, 173.7, 170.8, 169.2, 165.3, 162.8, 158.9],
    'دبی سوخت (L/h)': [7.7, 13.8, 27.5, 36.5, 41.5, 43.2, 44.4, 45.2, 43.5, 47.0, 48.5, 49.8, 45.2],
    'مصرف سوخت ویژه BSFC (g/kWh)': [769.3, 344.7, 343.4, 337.6, 331.7, 332.0, 321.4, 322.6, 308.2, 328.4, 338.8, 345.5, 361.3],
    'دمای هوای ورودی MAT (°C)': [25.5, 26.0, 29.0, 30.0, 32.0, 33.0, 35.0, 36.0, 37.0, 37.0, 38.0, 39.0, 39.0]
})

na_alt_data = pd.DataFrame({
    'ارتفاع پروازی (ft)': [0, 5000, 10100, 15335],
    'فشار بارومتریک (mbar)': [1014, 830, 696, 538],
    'بیشینه توان خروجی (hp)': [173, 144, 95, 90],
    'فشار منیفولد MAP (mbar)': [993, 795, 675, 518],
    'افت توان نسبی (%)': [0.0, 16.8, 45.1, 48.0]
})

turbo_alt_data = pd.DataFrame({
    'ارتفاع اسمی (ft)': [0, 5000, 9500, 17290, 30958, 38329, 43071],
    'ارتفاع چگالی معادل (ft)': [0, 6500, 12100, 21646, 38168, 48477, 53551],
    'فشار محفظه/محیط (mbar)': [1014, 830, 700, 521, 300, 203, 160],
    'نسبت فشار بوست (PR)': [1.00, 1.20, 1.45, 1.94, 3.30, 4.88, 4.36],
    'فشار منیفولد MAP (mbar)': [993, 995, 995, 995, 938, 977, 681],
    'توان خروجی ترمزی (hp)': [173, 175, 178, 180, 164, 159, 89],
    'نسبت توان به سطح دریا (%)': [100.0, 101.2, 102.9, 104.0, 94.8, 91.9, 51.4],
    'دمای بعد افترکولر (°C)': [31, 28, 25, 21, 26, 51, 48],
    'دبی سوخت (L/h)': [72.4, 73.0, 73.8, 74.5, 71.0, 68.0, 45.0]
})

# -----------------------------------------------------------------------------
# NAVIGATION TABS
# -----------------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "🍃 بخش ۱: موتور پایه تنفس طبیعی (NA)",
    "🚀 بخش ۲: موتور ارتقاءیافته (پرخوران دو مرحله‌ای)",
    "📊 بخش ۳: تحلیل مقایسه‌ای و تطبیقی",
    "⚙️ بخش ۴: شبیه‌ساز تعاملی و محاسبات ترمودینامیکی"
])

# -----------------------------------------------------------------------------
# TAB 1: NA ENGINE
# -----------------------------------------------------------------------------
with tab1:
    st.markdown('<div class="section-header">🍃 مشخصات و تحلیل عملکرد موتور پایه تنفس طبیعی مزدا RX-8 (13B-MSP)</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown('<div class="metric-card"><b>توان مرجع سطح دریا:</b><br><h3 style="color:#1e3c72;margin:0;">173 hp</h3><small>در دور 6219 RPM</small></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="metric-card"><b>توان بیشینه در ۵۰۰۰ پا:</b><br><h3 style="color:#1e3c72;margin:0;">144 hp</h3><small>در دور 6300 RPM (افت ۱۶.۸٪)</small></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="metric-card"><b>گشتاور بیشینه ۵۰۰۰ پا:</b><br><h3 style="color:#1e3c72;margin:0;">175.5 N.m</h3><small>در دور 5600 RPM</small></div>', unsafe_allow_html=True)
    with c4: st.markdown('<div class="metric-card"><b>بهترین مصرف سوخت BSFC:</b><br><h3 style="color:#1e3c72;margin:0;">308.2 g/kWh</h3><small>در 5880 RPM و تراتل 99%</small></div>', unsafe_allow_html=True)

    st.subheader("📊 جدول ماتریس داده‌های آزمون تجربی دینامومتر (ارتفاع ۵,۰۰۰ پا - فشار ۸۳۰ mbar)")
    st.dataframe(na_dyno_data, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        wot_data = na_dyno_data[na_dyno_data['تراتل (%)'] == 99].sort_values('دور موتور (RPM)')
        fig_na_power = go.Figure()
        fig_na_power.add_trace(go.Scatter(x=wot_data['دور موتور (RPM)'], y=wot_data['توان ترمزی (hp)'], mode='lines+markers', name='توان ترمزی (hp)', line=dict(color='#d9534f', width=3)))
        fig_na_power.add_trace(go.Scatter(x=wot_data['دور موتور (RPM)'], y=wot_data['گشتاور (N.m)'], mode='lines+markers', name='گشتاور (N.m)', yaxis='y2', line=dict(color='#0275d8', width=3, dash='dash')))
        fig_na_power.update_layout(title="منحنی توان و گشتاور موتور پایه در بار کامل (WOT)", xaxis_title="دور موتور (RPM)", yaxis=dict(title="توان (hp)", titlefont=dict(color='#d9534f')), yaxis2=dict(title="گشتاور (N.m)", titlefont=dict(color='#0275d8'), overlaying='y', side='right'), template="plotly_white", height=400)
        st.plotly_chart(fig_na_power, use_container_width=True)

    with c2:
        fig_na_map = go.Figure()
        fig_na_map.add_trace(go.Scatter(x=na_dyno_data['تراتل (%)'], y=na_dyno_data['فشار منیفولد MAP (mbar)'], mode='markers+lines', marker=dict(size=10, color=na_dyno_data['دور موتور (RPM)'], colorscale='Viridis', showscale=True, colorbar=dict(title="RPM")), line=dict(color='#2a5298', width=1.5)))
        fig_na_map.update_layout(title="تغییرات فشار منیفولد ورودی (MAP) بر حسب درصد تراتل", xaxis_title="تراتل (%)", yaxis_title="MAP (mbar)", template="plotly_white", height=400)
        st.plotly_chart(fig_na_map, use_container_width=True)

# -----------------------------------------------------------------------------
# TAB 2: TURBOCHARGED ENGINE
# -----------------------------------------------------------------------------
with tab2:
    st.markdown('<div class="section-header">🚀 مشخصات و عملکرد موتور ارتقاءیافته (پرخوران دو مرحله‌ای گرت)</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown('<div class="metric-card-turbo"><b>توان در ۱۸,۰۰۰ پا:</b><br><h3 style="color:#2b8a3e;margin:0;">180 hp</h3><small>۱۰۴٪ توان سطح دریا (Flat-Rating)</small></div>', unsafe_allow_html=True)
    with c2: st.markdown('<div class="metric-card-turbo"><b>توان در ۳۸,۳۰۰ پا:</b><br><h3 style="color:#2b8a3e;margin:0;">159 hp</h3><small>نسبت تراکم کمپرسور: 4.88</small></div>', unsafe_allow_html=True)
    with c3: st.markdown('<div class="metric-card-turbo"><b>سقف پروازی چگالی:</b><br><h3 style="color:#2b8a3e;margin:0;">53,551 ft</h3><small>توان ترمزی ۸۹ hp</small></div>', unsafe_allow_html=True)
    with c4: st.markdown('<div class="metric-card-turbo"><b>حداکثر بوست منیفولد:</b><br><h3 style="color:#2b8a3e;margin:0;">995 mbar</h3><small>تثبیت کامل فشار قبل تراتل</small></div>', unsafe_allow_html=True)

    st.subheader("📊 داده‌های عملکردی پرخوران دو مرحله‌ای در سلول مرجع تست ارتفاع")
    st.dataframe(turbo_alt_data, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        fig_turbo_pr = go.Figure()
        fig_turbo_pr.add_trace(go.Scatter(x=turbo_alt_data['ارتفاع اسمی (ft)'], y=turbo_alt_data['نسبت فشار بوست (PR)'], mode='lines+markers', name='نسبت فشار بوست (PR)', line=dict(color='#2b8a3e', width=3)))
        fig_turbo_pr.update_layout(title="تغییرات نسبت فشار تراکم پرخوران (PR) با ارتفاع", xaxis_title="ارتفاع اسمی (ft)", yaxis_title="نسبت فشار کمپرسور (PR)", template="plotly_white", height=400)
        st.plotly_chart(fig_turbo_pr, use_container_width=True)

    with c2:
        fig_turbo_temp = go.Figure()
        fig_turbo_temp.add_trace(go.Scatter(x=turbo_alt_data['ارتفاع اسمی (ft)'], y=turbo_alt_data['دمای بعد افترکولر (°C)'], mode='lines+markers', name='دمای ورودی منیفولد (°C)', line=dict(color='#f0ad4e', width=3)))
        fig_turbo_temp.update_layout(title="مدیریت حرارتی: دمای هوای خروجی از افترکولر بر حسب ارتفاع", xaxis_title="ارتفاع اسمی (ft)", yaxis_title="دمای هوای ورودی (°C)", template="plotly_white", height=400)
        st.plotly_chart(fig_turbo_temp, use_container_width=True)

# -----------------------------------------------------------------------------
# TAB 3: COMPARATIVE ANALYSIS
# -----------------------------------------------------------------------------
with tab3:
    st.markdown('<div class="section-header">📊 تحلیل مقایسه‌ای جامع: موتور پایه تنفس طبیعی در برابر پرخوران دو مرحله‌ای</div>', unsafe_allow_html=True)
    
    fig_comp_power = go.Figure()
    fig_comp_power.add_trace(go.Scatter(x=na_alt_data['ارتفاع پروازی (ft)'], y=na_alt_data['بیشینه توان خروجی (hp)'], mode='lines+markers', name='موتور پایه تنفس طبیعی (NA)', line=dict(color='#d9534f', width=3.5, dash='dash')))
    fig_comp_power.add_trace(go.Scatter(x=turbo_alt_data['ارتفاع اسمی (ft)'], y=turbo_alt_data['توان خروجی ترمزی (hp)'], mode='lines+markers', name='موتور ارتقاءیافته دو مرحله‌ای (Turbo)', line=dict(color='#2b8a3e', width=3.5)))
    fig_comp_power.update_layout(title="مقایسه منحنی حفظ توان با صعود ارتفاع (Power Retention vs Altitude)", xaxis_title="ارتفاع (ft)", yaxis_title="توان خروجی ترمزی (hp)", template="plotly_white", height=450)
    st.plotly_chart(fig_comp_power, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        fig_comp_map = go.Figure()
        fig_comp_map.add_trace(go.Scatter(x=na_alt_data['ارتفاع پروازی (ft)'], y=na_alt_data['فشار منیفولد MAP (mbar)'], mode='lines+markers', name='MAP - تنفس طبیعی', line=dict(color='#d9534f', width=2.5)))
        fig_comp_map.add_trace(go.Scatter(x=turbo_alt_data['ارتفاع اسمی (ft)'], y=turbo_alt_data['فشار منیفولد MAP (mbar)'], mode='lines+markers', name='MAP - پرخوران دو مرحله‌ای', line=dict(color='#2b8a3e', width=2.5)))
        fig_comp_map.update_layout(title="مقایسه فشار منیفولد ورودی (MAP)", xaxis_title="ارتفاع (ft)", yaxis_title="MAP (mbar)", template="plotly_white", height=380)
        st.plotly_chart(fig_comp_map, use_container_width=True)

    with c2:
        fig_comp_fuel = go.Figure()
        fig_comp_fuel.add_trace(go.Scatter(x=na_alt_data['ارتفاع پروازی (ft)'], y=[49.8, 44.4, 32.0, 28.0], mode='lines+markers', name='مصرف سوخت - تنفس طبیعی (L/h)', line=dict(color='#d9534f', width=2.5)))
        fig_comp_fuel.add_trace(go.Scatter(x=turbo_alt_data['ارتفاع اسمی (ft)'], y=turbo_alt_data['دبی سوخت (L/h)'], mode='lines+markers', name='مصرف سوخت - دو مرحله‌ای (L/h)', line=dict(color='#2b8a3e', width=2.5)))
        fig_comp_fuel.update_layout(title="مقایسه دبی سوخت مصرفی در بار کامل", xaxis_title="ارتفاع (ft)", yaxis_title="دبی سوخت (L/h)", template="plotly_white", height=380)
        st.plotly_chart(fig_comp_fuel, use_container_width=True)

# -----------------------------------------------------------------------------
# TAB 4: INTERACTIVE SIMULATOR CALCULATOR
# -----------------------------------------------------------------------------
with tab4:
    st.markdown('<div class="section-header">⚙️ محاسبات ترمودینامیکی و شبیه‌ساز تعاملی لحظه‌ای موتور ونکل</div>', unsafe_allow_html=True)
    
    st.sidebar.header("🎛️ تنظیمات پارامترهای ورودی")
    engine_mode = st.sidebar.radio("پیکربندی موتور:", ["موتور پایه تنفس طبیعی (NA)", "موتور ارتقاءیافته پرخوران دو مرحله‌ای"])
    sim_rpm = st.sidebar.slider("دور موتور (RPM):", 2000, 7000, 6000, 100)
    sim_throttle = st.sidebar.slider("درصد تراتل (%):", 10, 100, 100, 5)
    sim_alt = st.sidebar.slider("ارتفاع پروازی (ft):", 0, 50000, 5000, 1000)
    sim_temp = st.sidebar.slider("دمای محیط (°C):", -20, 45, 25, 1)

    p_ambient = 1013.25 * ((1.0 - 2.25577e-5 * sim_alt * 0.3048)**5.25588)
    if "تنفس طبیعی" in engine_mode:
        map_est = p_ambient * (0.45 + 0.53 * ((sim_throttle / 100.0)**0.8))
        power_est = 173.0 * (sim_rpm / 6219.0) * (map_est / 993.0) * ((304.15 / (sim_temp + 273.15))**0.5) * (sim_throttle / 100.0)
        fuel_est = (power_est * 0.7457 * 330.0 / 740.0) if power_est > 10 else 7.5
    else:
        required_map = 995.0 * (sim_throttle / 100.0)
        pr_est = max(1.00, min(5.0, required_map / max(p_ambient, 150.0)))
        map_est = p_ambient * pr_est * (0.45 + 0.53 * ((sim_throttle / 100.0)**0.8))
        power_est = min(182.0, 175.0 * (sim_rpm / 6200.0) * (map_est / 993.0) * (sim_throttle / 100.0))
        fuel_est = (power_est * 0.7457 * 380.0 / 740.0) if power_est > 10 else 12.0

    bsfc_est = (fuel_est * 740.0 / (power_est * 0.7457)) if power_est > 5 else 750.0
    torque_est = (power_est * 712.7) / sim_rpm if sim_rpm > 0 else 0.0

    st.subheader(f"📊 نتایج شبیه‌سازی ترمودینامیکی برای حالت: {engine_mode}")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("فشار منیفولد (MAP)", f"{map_est:.1f} mbar")
    col2.metric("توان خروجی", f"{power_est:.1f} hp")
    col3.metric("گشتاور ترمزی", f"{torque_est:.1f} N.m")
    col4.metric("دبی سوخت", f"{fuel_est:.1f} L/h")
    col5.metric("مصرف سوخت ویژه", f"{bsfc_est:.1f} g/kWh")

    st.markdown("---")
    st.subheader("📈 دیاگرام فشار - حجم (P-V Indicator Diagram)")
    theta = np.linspace(0, 360, 360)
    v_min, v_max = 70.0, 654.0
    v_cr = v_min + (v_max - v_min) * 0.5 * (1 - np.cos(np.radians(theta)))
    p_pv = np.zeros_like(theta)
    for i, t in enumerate(theta):
        if t <= 180: p_pv[i] = (map_est / 1000.0) * ((v_max / v_cr[i])**1.33)
        else: p_pv[i] = (map_est / 1000.0 * 3.8) * ((v_min / v_cr[i])**1.30)

    fig_pv = go.Figure()
    fig_pv.add_trace(go.Scatter(x=v_cr, y=p_pv, mode='lines', line=dict(color='#1e3c72', width=3), fill='toself', fillcolor='rgba(30,60,114,0.1)'))
    fig_pv.update_layout(title=f"دیاگرام فشار - حجم (P-V Diagram) در {sim_rpm} RPM و MAP = {map_est:.0f} mbar", xaxis_title="حجم محفظه (cc)", yaxis_title="فشار (bar)", template="plotly_white", height=400)
    st.plotly_chart(fig_pv, use_container_width=True)

st.markdown("---")
st.caption("🌐 سامانه شبیه‌سازی ترمودینامیکی موتور ونکل مزدا RX-8 - نسخه نهایی v50")
