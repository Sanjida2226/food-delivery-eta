import streamlit as st, pandas as pd, joblib, time

st.set_page_config(page_title="FoodDash — Order Food", page_icon="🍔", layout="wide")
st.markdown("""
<style>
.stApp{background:linear-gradient(135deg,#fff1e6,#ffe4ec 45%,#e3f2fd);color:#222}
.hero{background:linear-gradient(135deg,#ff512f,#dd2476 60%,#7b2ff7);padding:34px;border-radius:28px;color:white;text-align:center;box-shadow:0 25px 50px rgba(221,36,118,.45),inset 0 2px 0 rgba(255,255,255,.5);transform:perspective(900px) rotateX(4deg);animation:float 3.5s ease-in-out infinite}
@keyframes float{0%,100%{transform:perspective(900px) rotateX(4deg) translateY(0)}50%{transform:perspective(900px) rotateX(2deg) translateY(-8px)}}
.hero h1{margin:0;font-size:52px;text-shadow:0 4px 0 rgba(0,0,0,.18),0 10px 24px rgba(0,0,0,.35)}
.card{background:linear-gradient(160deg,#ffffff,#fff5ee);padding:20px;border-radius:22px;box-shadow:0 18px 35px rgba(0,0,0,.16),inset 0 1px 0 #fff;margin-bottom:16px;border:1px solid #ffd9c7;transition:transform .25s ease,box-shadow .25s ease;transform-style:preserve-3d}
.card:hover{transform:perspective(700px) rotateY(-6deg) rotateX(5deg) translateY(-8px) scale(1.03);box-shadow:0 30px 55px rgba(255,81,47,.35)}
.card h3{font-size:24px;text-shadow:0 2px 0 #ffe1d6}
.price{color:#e63946;font-weight:900;font-size:24px;text-shadow:0 2px 0 #ffd6da}
.big{font-size:60px;font-weight:900;color:#ff512f;text-align:center;text-shadow:0 4px 0 #ffd9c7,0 12px 24px rgba(255,81,47,.35)}
div.stButton>button{background:linear-gradient(180deg,#ff7a45,#ff512f);color:white;border:0;border-radius:14px;font-weight:800;box-shadow:0 8px 0 #c93a1d,0 16px 28px rgba(255,81,47,.4);transition:all .15s}
div.stButton>button:hover{transform:translateY(-3px);box-shadow:0 11px 0 #c93a1d,0 20px 32px rgba(255,81,47,.45)}
div.stButton>button:active{transform:translateY(5px);box-shadow:0 3px 0 #c93a1d}
</style>
<div class="hero"><h1>🍔 FoodDash</h1><p>Order food · Track delivery · Smart ETA prediction</p></div>
""", unsafe_allow_html=True)

model = joblib.load("model.pkl")
MENU = [  # name, restaurant, price, prep, category
 ("🍔 Beef Burger","Sanjida Kitchen",320,15,"Burger"),("🍕 Cheese Pizza","Pizza House",650,25,"Pizza"),
 ("🍗 Fried Chicken","Chicken Point",280,18,"Chicken"),("🍜 Chicken Noodles","Noodle Bar",240,12,"Noodles"),
 ("🍛 Biryani","Dhaka Biryani",350,20,"Biryani"),("🥗 Fresh Salad","Healthy Bowl",180,8,"Healthy"),
 ("🍣 Sushi Platter","Sushi Corner",850,28,"Sushi"),("🍰 Chocolate Cake","Sweet Home",220,10,"Dessert"),
 ("🍔 Chicken Burger","Burger Lab",250,12,"Burger"),("🍕 BBQ Pizza","Pizza Hut Style",750,27,"Pizza"),
 ("🍗 Chicken Wings","KFC Style",320,16,"Chicken"),("🍜 Beef Ramen","Ramen House",420,18,"Noodles"),
 ("🍛 Kacchi Biryani","Sultans Dine Style",480,25,"Biryani"),("🥙 Shawarma","Arabian Kitchen",200,10,"Healthy"),
 ("🍱 Bento Box","Tokyo Table",620,22,"Sushi"),("🧁 Cupcake","Cake Studio",150,6,"Dessert"),
 ("🌮 Tacos","Mexican Corner",300,14,"Burger"),("🥘 Butter Chicken","Indian Spice",450,24,"Chicken"),
 ("🍝 Pasta Alfredo","Italian Table",380,17,"Noodles"),("☕ Cold Coffee","Coffee Day",180,5,"Dessert"),
]
if "cart" not in st.session_state: st.session_state.cart = {}
if "order" not in st.session_state: st.session_state.order = None
if "history" not in st.session_state: st.session_state.history = []
if "fav" not in st.session_state: st.session_state.fav = set()

tab1, tab2, tab3, tab4 = st.tabs(["🏠 Home / Menu","🛒 Cart & Checkout","🛵 Track Order","👤 Profile & Help"])
with tab1:
    st.info("🎉 Offer: FOOD10 = 10% off · FREEDEL = Free delivery · First order e special discount!")
    st.subheader("Popular Restaurants Near You")
    restaurants = sorted(set(m[1] for m in MENU))
    picked = st.selectbox("🔍 Search food or restaurant", [""] + restaurants + sorted(set(m[0] for m in MENU)),
        format_func=lambda x: "Type / select restaurant or food..." if x=="" else x)
    search = picked
    cats = ["All"] + sorted(set(m[4] for m in MENU))
    cat = st.selectbox("Category", cats)
    sort = st.selectbox("Sort by", ["Popular","Price: Low to High","Price: High to Low","Fastest Prep"])
    items = [m for m in MENU if (cat=="All" or m[4]==cat) and (search.lower() in m[0].lower() or search.lower() in m[1].lower())]
    if sort=="Price: Low to High": items.sort(key=lambda x:x[2])
    if sort=="Price: High to Low": items.sort(key=lambda x:-x[2])
    if sort=="Fastest Prep": items.sort(key=lambda x:x[3])
    if not items: st.warning("Kono khabar pawa jay nai.")
    cols = st.columns(4)
    for i,(name,rest,price,prep,category) in enumerate(items):
        with cols[i%4]:
            st.markdown(f'<div class="card"><h3>{name}</h3><p>{rest}</p><p class="price">৳{price}</p><p>⭐ 4.{abs(hash(name))%5+4} rating · ⏱️ Prep {prep} min</p></div>', unsafe_allow_html=True)
            qty = st.number_input("Qty",1,10,1,key=f"qty{name}")
            if st.button(f"Add to Cart", key=f"add{name}"):
                st.session_state.cart[name] = st.session_state.cart.get(name,0)+int(qty)
                st.success(f"{name} ×{qty} added!")
            if st.button("❤️ Favorite" if name not in st.session_state.fav else "💔 Unfavorite", key=f"fav{name}"):
                st.session_state.fav.symmetric_difference_update({name}); st.rerun()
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
        promo = st.text_input("Promo Code (try FOOD10 / FREEDEL)")
        discount = round(total*0.10) if promo.strip().upper()=="FOOD10" else 0
        if discount: st.success(f"Promo applied! ৳{discount} discount")
        if st.button("🗑️ Clear Cart"): st.session_state.cart={}; st.rerun()
        st.markdown(f"### Subtotal: ৳{total}  ·  Discount: ৳{discount}  ·  Payable: ৳{total-discount}")
        st.subheader("📍 Delivery Details")
        customer=st.text_input("Your Name","Sanjida")
        address=st.text_input("Delivery Address","Chashara, Narayanganj")
        distance=st.slider("Distance from Restaurant (km)",0.5,20.0,5.0,0.1)
        weather=st.selectbox("Weather",["Clear","Rainy","Foggy","Snowy","Windy"])
        traffic=st.selectbox("Traffic",["Low","Medium","High"])
        vehicle=st.selectbox("Vehicle",["Bike","Scooter","Car"])
        payment=st.selectbox("Payment Method",["Cash on Delivery","bKash","Card"])
        slot=st.selectbox("Delivery Time",["As soon as possible","In 1 hour","In 2 hours","Tonight 8 PM"])
        note=st.text_input("Note for Courier (optional)")
        if st.button("✅ Place Order",use_container_width=True):
            X=pd.DataFrame([{"Distance_km":distance,"Weather":weather,"Traffic_Level":traffic,
                "Time_of_Day":"Evening","Vehicle_Type":vehicle,"Preparation_Time_min":prep_max,
                "Courier_Experience_yrs":4}])
            eta=float(model.predict(X)[0])
            fee=0 if promo.strip().upper()=="FREEDEL" else 40+distance*8+(30 if traffic=="High" else 15 if traffic=="Medium" else 0)
            st.session_state.order={"customer":customer,"address":address,"eta":eta,"fee":fee,
                "total":total-discount+fee,"payment":payment,"slot":slot,"note":note,"items":dict(st.session_state.cart),"distance":distance}
            st.session_state.history.append(st.session_state.order); st.session_state.cart={}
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
        c1,c2,c3=st.columns(3); c1.metric("Delivery Fee",f"৳{o['fee']:.0f}"); c2.metric("Total to Pay",f"৳{o['total']:.0f}"); c3.metric("Payment",o.get("payment","Cash"))
        st.write(f"🕐 {o.get('slot','')}  ·  📝 {o.get('note','') or 'No note'}")
        st.map(pd.DataFrame({"lat":[23.6238,23.6300],"lon":[90.5000,90.5100]}))
        st.caption("📍 Restaurant → Your location (demo map)")
        steps=["✅ Order confirmed","👨‍🍳 Restaurant preparing","🛵 Courier picked up","📍 On the way","🏠 Delivered"]
        stage=st.slider("Order Status (demo)",0,4,2)
        for i,s in enumerate(steps):
            st.write(("🟢 " if i<=stage else "⚪ ")+s)
        st.progress((stage+1)/5)
        if o["eta"]>60: st.error("⚠️ Delivery late hote pare — traffic/weather kharap.")
        else: st.success("✅ Delivery time moto pouchabe.")
if st.session_state.history:
    st.subheader("🧾 Order History")
    for h in reversed(st.session_state.history):
        st.write(f"Order: {', '.join(h['items'])} · ৳{h['total']:.0f} · ETA {h['eta']:.0f} min · {h['address']}")
if st.session_state.fav: st.write("❤️ Favorites:", ", ".join(st.session_state.fav))
with tab4:
    st.subheader("👤 My Profile")
    st.write("**Name:** Sanjida Akter")
    st.write("**Address:** Chashara, Narayanganj")
    st.write(f"**Total Orders:** {len(st.session_state.history)}")
    st.write(f"**Favorites:** {', '.join(st.session_state.fav) if st.session_state.fav else 'None yet'}")
    if st.session_state.history and st.button("🔁 Reorder Last Order"):
        st.session_state.cart = dict(st.session_state.history[-1]["items"]); st.success("Last order cart e add hoise!")
    st.subheader("💬 Help / FAQ")
    st.write("**Delivery late hole?** Track Order tab e status dekho.")
    st.write("**Promo code?** FOOD10 ar FREEDEL use koro.")
    st.write("**Payment?** Cash, bKash, Card — sob chole.")
    msg = st.text_input("Support e message dao")
    if st.button("Send Message") and msg: st.success("Message pathano hoise! Support team reply dibe.")
st.caption("FoodDash · ETA powered by Machine Learning model trained on food delivery data")
