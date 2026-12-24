import streamlit as st, pandas as pd, joblib

st.set_page_config(page_title="Delivery ETA & Surge Estimator", page_icon="🛵", layout="wide")
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#0f0c29,#302b63,#24243e);color:#fff}
.hero{background:linear-gradient(90deg,#ff512f,#dd2476);padding:28px;border-radius:20px;text-align:center;box-shadow:0 15px 40px rgba(0,0,0,.45)}
.hero h1{margin:0;font-size:42px}.hero p{opacity:.92}
.card{background:rgba(255,255,255,.09);border:1px solid rgba(255,255,255,.18);padding:20px;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.3)}
.big{font-size:56px;font-weight:800;text-align:center;color:#ffd166}
label{color:#fff!important}
</style>
<div class="hero"><h1>🛵 Delivery ETA & Surge Estimator</h1>
<p>Food Delivery Time Prediction · Data Mining Assignment (Track C) · Sanjida Akter</p></div>
""", unsafe_allow_html=True)
st.write("")
model = joblib.load("model.pkl")
left, right = st.columns([1,1])
with left:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("📦 Order Details")
    distance = st.slider("Distance (km)", 0.5, 20.0, 5.0, 0.1)
    weather = st.selectbox("Weather", ["Clear","Rainy","Foggy","Snowy","Windy"])
    traffic = st.selectbox("Traffic Level", ["Low","Medium","High"])
    time_of_day = st.selectbox("Time of Day", ["Morning","Afternoon","Evening","Night"])
    vehicle = st.selectbox("Vehicle Type", ["Bike","Scooter","Car"])
    prep = st.slider("Preparation Time (min)", 5, 30, 15)
    experience = st.slider("Courier Experience (years)", 0, 10, 3)
    go = st.button("🚀 Estimate Delivery Time", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)
with right:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.subheader("⏱️ Prediction Result")
    if go:
        X = pd.DataFrame([{"Distance_km":distance,"Weather":weather,"Traffic_Level":traffic,
            "Time_of_Day":time_of_day,"Vehicle_Type":vehicle,"Preparation_Time_min":prep,
            "Courier_Experience_yrs":experience}])
        eta = float(model.predict(X)[0])
        fee = 40 + distance*8 + (30 if traffic=="High" else 15 if traffic=="Medium" else 0) + (20 if weather in ["Rainy","Snowy"] else 0)
        st.markdown(f'<div class="big">{eta:.0f} min</div>', unsafe_allow_html=True)
        st.progress(min(eta/120,1.0))
        c1,c2,c3 = st.columns(3)
        c1.metric("ETA", f"{eta:.1f} min"); c2.metric("Delivery Fee", f"৳{fee:.0f}"); c3.metric("Distance", f"{distance} km")
        if eta > 60: st.error("⚠️ SLA DELAY RISK — warn customer, add surge fee, assign experienced courier.")
        elif eta > 45: st.warning("🟡 Moderate ETA — keep customer updated.")
        else: st.success("✅ Within normal SLA — good to dispatch.")
        st.write(f"**Route:** {distance} km · {weather} · {traffic} traffic · {vehicle} · prep {prep} min")
    else:
        st.info("Left side e order details diye **Estimate** button e click koro.")
        st.metric("Model", "Lasso Regression"); st.metric("Accuracy (R²)", "0.822"); st.metric("Avg Error (MAE)", "6.15 min")
    st.markdown('</div>', unsafe_allow_html=True)
st.write("")
st.subheader("📊 Model Performance")
st.dataframe(pd.read_csv("model_comparison.csv"), use_container_width=True, hide_index=True)
st.subheader("🧪 Test Scenarios")
st.dataframe(pd.read_csv("test_scenarios.csv"), use_container_width=True, hide_index=True)
st.caption("Dataset: Kaggle denkuznetz/food-delivery-time-prediction · 1,000 records · random_state=287")
