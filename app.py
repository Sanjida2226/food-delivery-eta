import streamlit as st, pandas as pd, joblib, time

st.set_page_config(page_title="FoodDash — Order Food", page_icon="🍔", layout="wide")
st.markdown("""
<style>
.stApp{background:#fff8f0;color:#222}
.hero{background:linear-gradient(90deg,#ff512f,#ff9966);padding:26px;border-radius:22px;color:white;text-align:center;box-shadow:0 12px 30px rgba(255,81,47,.35)}
.hero h1{margin:0;font-size:44px}
.card{background:white;padding:18px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,.10);margin-bottom:14px;border:1px solid #ffe1d6}
.price{color:#e63946;font-weight:800;font-size:20px}
.big{font-size:54px;font-weight:900;color:#ff512f;text-align:center}
div.stButton>button{background:#ff512f;color:white;border:0;border-radius:12px;font-weight:700}
</style>
<div class="hero"><h1>🍔 FoodDash</h1><p>Order food · Track delivery · Smart ETA prediction</p></div>
""", unsafe_allow_html=True)

model = joblib.load("model.pkl")
MENU = [
 ("🍔 Beef Burger","Sanjida Kitchen",320,15),("🍕 Cheese Pizza","Pizza House",650,25),
 ("🍗 Fried Chicken","Chicken Point",280,18),("🍜 Chicken Noodles","Noodle Bar",240,12),
 ("🍛 Biryani","Dhaka Biryani",350,20),("🥗 Fresh Salad","Healthy Bowl",180,8),
 ("🍣 Sushi Platter","Sushi Corner",850,28),("🍰 Chocolate Cake","Sweet Home",220,10),
]
if "cart" not in st.session_state: st.session_state.cart = {}
if "order" not in st.session_state: st.session_state.order = None

tab1, tab2, tab3 = st.tabs(["🏠 Home / Menu","🛒 Cart & Checkout","🛵 Track Order"])
with tab1:
    st.subheader("Popular Restaurants Near You")
    cols = st.columns(4)
    for i,(name,rest,price,prep) in enumerate(MENU):
        with cols[i%4]:
            st.markdown(f'<div class="card"><h3>{name}</h3><p>{rest}</p><p class="price">৳{price}</p><p>⏱️ Prep {prep} min</p></div>', unsafe_allow_html=True)
            if st.button(f"Add to Cart", key=f"add{i}"):
                st.session_state.cart[name] = st.session_state.cart.get(name,0)+1
                st.success(f"{name} added!")
    st.info(f"🛒 Cart e {sum(st.session_state.cart.values())} ta item ase. Cart & Checkout tab e jao.")

with tab2:
    st.subheader("🛒 Your Cart")
    if not st.session_state.cart:
        st.warning("Cart khali. Home tab theke khabar add koro.")
    else:
        total=0; prep_max=0
        for name,qty in list(st.session_state.cart.items()):
            item=[m for m in MENU if m[0]==name][0]; total+=item[2]*qty; prep_max=max(prep_max,item[3])
            c1,c2,c3=st.columns([3,1,1]); c1.write(f"{name} × {qty}"); c2.write(f"৳{item[2]*qty}")
            if c3.button("Remove",key=f"rm{name}"): del st.session_state.cart[name]; st.rerun()
        st.markdown(f"### Subtotal: ৳{total}")
        st.subheader("📍 Delivery Details")
        customer=st.text_input("Your Name","Sanjida")
        address=st.text_input("Delivery Address","Chashara, Narayanganj")
        distance=st.slider("Distance from Restaurant (km)",0.5,20.0,5.0,0.1)
        weather=st.selectbox("Weather",["Clear","Rainy","Foggy","Snowy","Windy"])
        traffic=st.selectbox("Traffic",["Low","Medium","High"])
        vehicle=st.selectbox("Vehicle",["Bike","Scooter","Car"])
        if st.button("✅ Place Order",use_container_width=True):
            X=pd.DataFrame([{"Distance_km":distance,"Weather":weather,"Traffic_Level":traffic,
                "Time_of_Day":"Evening","Vehicle_Type":vehicle,"Preparation_Time_min":prep_max,
                "Courier_Experience_yrs":4}])
            eta=float(model.predict(X)[0])
            fee=40+distance*8+(30 if traffic=="High" else 15 if traffic=="Medium" else 0)
            st.session_state.order={"customer":customer,"address":address,"eta":eta,"fee":fee,
                "total":total+fee,"items":dict(st.session_state.cart),"distance":distance}
            st.session_state.cart={}
            st.success("Order placed! Track Order tab e dekho 🛵")

with tab3:
    st.subheader("🛵 Live Order Tracking")
    o=st.session_state.order
    if not o:
        st.info("Ekhono order nai. Menu theke khabar niye order koro.")
    else:
        st.markdown(f'<div class="big">{o["eta"]:.0f} min</div>',unsafe_allow_html=True)
        st.write(f"**{o['customer']}** · {o['address']} · {o['distance']} km")
        st.write("Items:", ", ".join(f"{k} ×{v}" for k,v in o["items"].items()))
        c1,c2=st.columns(2); c1.metric("Delivery Fee",f"৳{o['fee']:.0f}"); c2.metric("Total to Pay",f"৳{o['total']:.0f}")
        steps=["✅ Order confirmed","👨‍🍳 Restaurant preparing","🛵 Courier picked up","📍 On the way","🏠 Delivered"]
        stage=st.slider("Order Status (demo)",0,4,2)
        for i,s in enumerate(steps):
            st.write(("🟢 " if i<=stage else "⚪ ")+s)
        st.progress((stage+1)/5)
        if o["eta"]>60: st.error("⚠️ Delivery late hote pare — traffic/weather kharap.")
        else: st.success("✅ Delivery time moto pouchabe.")
st.caption("FoodDash · ETA powered by Machine Learning model trained on food delivery data")
