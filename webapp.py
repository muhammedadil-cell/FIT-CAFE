import streamlit as st
import pandas as pd
import os
from datetime import datetime

# --- 1. SETUP ---
st.set_page_config(page_title="Muscle & Masala", page_icon="💪", layout="wide")

st.markdown("""
    <style>
    .stApp { background: linear-gradient(to bottom right, #0f0c29, #302b63, #24243e); color: white; }
    h1 { color: #00ff88; text-shadow: 2px 2px 4px #000000; font-family: 'Helvetica Neue', sans-serif; }
    .stButton>button { background-color: #00ff88; color: black; border-radius: 20px; font-weight: bold; border: none; }
    .stButton>button:hover { background-color: #00cc6a; transform: scale(1.05); }
    div[data-testid="stVerticalBlock"] > div > div[data-testid="stVerticalBlock"] {
        background-color: rgba(255, 255, 255, 0.05); border-radius: 15px; padding: 15px; border: 1px solid rgba(255, 255, 255, 0.1);
    }
    div[data-testid="stMetricValue"] { color: #00ff88 !important; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. CONFIGURATION ---
EXCHANGE_RATE = 216.0 
SHOP_PHONE = "+91 98460 12345" 
USER_DB_FILE = "users_db.csv" 
SALES_DB_FILE = "sales_report.csv"
MENU_DB_FILE = "menu_db.csv"

# --- 3. DATABASE INIT ---
def init_db():
    if not os.path.isfile(USER_DB_FILE):
        df = pd.DataFrame(columns=["username", "password", "name", "gender", "age", "height", "target_weight", "diet_pref"])
        df.to_csv(USER_DB_FILE, index=False)
    
    if os.path.isfile(SALES_DB_FILE):
        try: pd.read_csv(SALES_DB_FILE)
        except: os.remove(SALES_DB_FILE)
    
    # --- NEW: ADDED 'STOCK' COLUMN ---
    if not os.path.isfile(MENU_DB_FILE):
        default_menu = [
            {"name": "Puttu & Kadala", "quantity": "1 Kutti", "calories": 400, "protein": 18, "carbs": 75, "fats": 5, "type": "gain", "meal_time": "Breakfast", "category": "Veg", "price": 80, "stock": 20},
            {"name": "Appam & Egg Roast", "quantity": "3 Appam", "calories": 450, "protein": 16, "carbs": 60, "fats": 15, "type": "gain", "meal_time": "Breakfast", "category": "Non-Veg", "price": 100, "stock": 15},
            {"name": "Oatmeal & Honey", "quantity": "1 Bowl", "calories": 250, "protein": 8, "carbs": 45, "fats": 4, "type": "loss", "meal_time": "Breakfast", "category": "Veg", "price": 120, "stock": 30},
            {"name": "Kerala Fish Curry", "quantity": "Full Meal", "calories": 550, "protein": 30, "carbs": 80, "fats": 10, "type": "gain", "meal_time": "Lunch", "category": "Non-Veg", "price": 160, "stock": 10},
            {"name": "Chicken Mandi", "quantity": "Quarter Pc", "calories": 300, "protein": 40, "carbs": 2, "fats": 15, "type": "loss", "meal_time": "Lunch", "category": "Non-Veg", "price": 180, "stock": 12},
            {"name": "Chicken Biryani", "quantity": "1 Plate", "calories": 900, "protein": 45, "carbs": 110, "fats": 35, "type": "gain", "meal_time": "Lunch", "category": "Non-Veg", "price": 250, "stock": 25},
            {"name": "Kattan Chaya", "quantity": "1 Cup", "calories": 5, "protein": 0, "carbs": 1, "fats": 0, "type": "loss", "meal_time": "Snack", "category": "Veg", "price": 15, "stock": 100},
            {"name": "Shawarma Roll", "quantity": "1 Roll", "calories": 600, "protein": 30, "carbs": 50, "fats": 25, "type": "gain", "meal_time": "Snack", "category": "Non-Veg", "price": 140, "stock": 50},
            {"name": "Grilled Fish", "quantity": "200g", "calories": 300, "protein": 40, "carbs": 0, "fats": 12, "type": "loss", "meal_time": "Dinner", "category": "Non-Veg", "price": 320, "stock": 8},
            {"name": "Parotta & Chicken", "quantity": "2 Pcs", "calories": 700, "protein": 35, "carbs": 80, "fats": 30, "type": "gain", "meal_time": "Dinner", "category": "Non-Veg", "price": 180, "stock": 20},
        ]
        df = pd.DataFrame(default_menu)
        df.to_csv(MENU_DB_FILE, index=False)

init_db()

# --- 4. FUNCTIONS ---
def get_menu(): return pd.read_csv(MENU_DB_FILE)
def save_menu(df): df.to_csv(MENU_DB_FILE, index=False)

def login_user(username, password):
    if not os.path.isfile(USER_DB_FILE): return None
    try:
        df = pd.read_csv(USER_DB_FILE, dtype=str)
        clean_user = str(username).strip(); clean_pass = str(password).strip()
        user = df[(df['username'] == clean_user) & (df['password'] == clean_pass)]
        if not user.empty:
            user_data = user.iloc[0].to_dict()
            user_data['age'] = int(user_data['age']); user_data['height'] = float(user_data['height'])
            user_data['target_weight'] = float(user_data['target_weight'])
            return user_data
    except: return None
    return None

def register_user(username, password, name, gender, age, height, target, diet):
    try:
        df = pd.read_csv(USER_DB_FILE, dtype=str)
        if str(username).strip() in df['username'].values: return False
    except: pass
    new_user = pd.DataFrame({
        "username": [username], "password": [password], "name": [name],
        "gender": [gender], "age": [age], "height": [height], "target_weight": [target], "diet_pref": [diet]
    })
    if not os.path.isfile(USER_DB_FILE): new_user.to_csv(USER_DB_FILE, index=False)
    else: new_user.to_csv(USER_DB_FILE, mode='a', header=False, index=False)
    return True

# --- STOCK UPDATE FUNCTION ---
def update_stock(items_sold):
    menu_df = pd.read_csv(MENU_DB_FILE)
    for item in items_sold:
        # Decrease stock by 1 for each item sold
        menu_df.loc[menu_df['name'] == item['name'], 'stock'] -= 1
    menu_df.to_csv(MENU_DB_FILE, index=False)

def save_order(name, items, total_inr):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    # Update Stock First
    update_stock(items)
    
    # Save Sales
    for item in items:
        new_row = pd.DataFrame({
            "Date": [timestamp], "Customer": [name], "Item_Name": [item['name']],
            "Category": [item['category']], "Price": [item['price']]
        })
        if not os.path.isfile(SALES_DB_FILE): new_row.to_csv(SALES_DB_FILE, index=False)
        else: new_row.to_csv(SALES_DB_FILE, mode='a', header=False, index=False)

# --- 5. SIDEBAR NAVIGATION ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2586/2586703.png", width=80)
st.sidebar.markdown("## 🧭 Navigation")
app_mode = st.sidebar.radio("Go to", ["🛍️ Customer Shop", "💼 Manager Admin"])

if 'logged_in' not in st.session_state: st.session_state['logged_in'] = False

# ==========================================
# MODE 1: MANAGER ADMIN (RESTOCK HERE)
# ==========================================
if app_mode == "💼 Manager Admin":
    st.title("💼 Manager Dashboard")
    st.markdown("---")
    admin_pass = st.text_input("🔑 Enter Admin Password", type="password", key="admin_pwd_unique")
    
    if admin_pass == "admin123":
        st.success("Access Granted")
        tab_a, tab_b = st.tabs(["📦 Inventory Management", "💰 Sales Report"])
        
        with tab_a:
            st.write("### 📦 Stock & Price Manager")
            st.info("💡 Edit the **'stock'** column to restock items!")
            menu_df = get_menu()
            edited_menu = st.data_editor(menu_df, num_rows="dynamic", key="menu_editor_widget")
            if st.button("💾 SAVE CHANGES", key="save_menu_btn"):
                save_menu(edited_menu)
                st.success("Inventory Updated!")
        
        with tab_b:
            st.write("### 📈 Sales Data")
            if os.path.isfile(SALES_DB_FILE):
                try:
                    df_sales = pd.read_csv(SALES_DB_FILE)
                    if not df_sales.empty:
                        m1, m2 = st.columns(2)
                        m1.metric("Total Revenue", f"₹ {df_sales['Price'].sum()}")
                        m2.metric("Items Sold", len(df_sales))
                        st.dataframe(df_sales, use_container_width=True)
                        st.bar_chart(df_sales['Item_Name'].value_counts())
                    else: st.info("No sales yet.")
                except: st.error("Database error.")
            else: st.info("No database found.")
    
    elif admin_pass != "": st.error("Incorrect Password")

# ==========================================
# MODE 2: CUSTOMER SHOP (SELL & DEDUCT STOCK)
# ==========================================
elif app_mode == "🛍️ Customer Shop":
    
    if not st.session_state['logged_in']:
        st.sidebar.divider()
        tab1, tab2 = st.sidebar.tabs(["Login", "Register"])
        with tab1:
            l_user = st.text_input("Username", key="l_user"); l_pass = st.text_input("Password", type="password", key="l_pass")
            if st.button("🚀 LOGIN", key="l_btn"):
                user_data = login_user(l_user, l_pass)
                if user_data: st.session_state['logged_in'] = True; st.session_state['user_data'] = user_data; st.rerun()
                else: st.error("Invalid")
        with tab2:
            r_user = st.text_input("New Username", key="r_user"); r_pass = st.text_input("Password", type="password", key="r_pass"); r_name = st.text_input("Name", key="r_name")
            c1, c2 = st.columns(2)
            r_gen = c1.radio("Gender", ["Male", "Female"], key="r_gen"); r_age = c1.number_input("Age", 10, 90, 25, key="r_age")
            r_ht = c2.number_input("Height", 100, 250, 175, key="r_ht"); r_tg = c2.number_input("Target Kg", 30, 200, 65, key="r_tg")
            r_diet = st.radio("Diet", ["Non-Veg", "Veg Only"], key="r_diet")
            if st.button("✅ REGISTER", key="r_btn"):
                if register_user(r_user, r_pass, r_name, r_gen, r_age, r_ht, r_tg, r_diet): st.success("Registered! Please Login."); 
                else: st.error("Username Taken")
        st.title("💪 Muscle & Masala"); st.info("👈 Login to Order")

    else:
        user = st.session_state['user_data']
        st.sidebar.success(f"User: {user['name']}")
        curr_w = st.sidebar.number_input("Current Weight (kg)", 30.0, 200.0, float(user['target_weight'])+5.0, key="upd_w")
        days = st.sidebar.number_input("Days/Wk", 0, 7, 3, key="upd_d")
        if st.sidebar.button("🚪 LOGOUT", key="out_btn"): st.session_state['logged_in'] = False; st.rerun()

        st.title(f"🍽️ Menu for {user['name']}")
        bmr = (10 * curr_w) + (6.25 * user['height']) - (5 * user['age']) + (5 if user['gender']=="Male" else -161)
        mult = 1.2 if days==0 else 1.375 if days<=2 else 1.55 if days<=4 else 1.725
        tdee = bmr * mult
        daily_cal = tdee - 500 if curr_w > user['target_weight'] else tdee + 500
        if curr_w == user['target_weight']: daily_cal = tdee
        goal = "loss" if curr_w > user['target_weight'] else "gain"
        status = "FAT LOSS" if goal == "loss" else "MUSCLE GAIN"

        with st.container():
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("🎯 GOAL", f"{status} → {user['target_weight']}kg")
            k2.metric("🔥 LIMIT", f"{int(daily_cal)}")
            k3.metric("🥗 DIET", user['diet_pref'])
            k4.metric("🏋️ WORKOUT", f"{days} Days")

        # LOAD MENU & STOCK
        menu_df = get_menu()
        st.write("---")
        st.subheader("📋 Select Your Meal")
        selected_items = []
        tabs = st.tabs(["🍳 Breakfast", "🍛 Lunch", "🥙 Snack", "🍗 Dinner"])
        
        def show_menu(m_name, t_idx):
            with tabs[t_idx]:
                filt = menu_df[(menu_df['meal_time']==m_name) & (menu_df['type']==goal)]
                if user['diet_pref'] == "Veg Only": filt = filt[filt['category']=="Veg"]
                
                c1, c2 = st.columns(2)
                for idx, row in filt.iterrows():
                    col = c1 if idx % 2 == 0 else c2
                    with col:
                        # --- STOCK CHECK ---
                        current_stock = int(row['stock'])
                        if current_stock > 0:
                            # Available
                            with st.container(border=True):
                                col_check, col_details = st.columns([1, 4])
                                with col_check:
                                    is_sel = st.checkbox("", key=f"{row['name']}_{m_name}_{idx}")
                                with col_details:
                                    st.markdown(f"#### {row['name']}")
                                    st.caption(f"📏 {row['quantity']} | 📦 **Stock: {current_stock}**") # Show Stock
                                    st.write(f"💰 **₹{row['price']}**")
                                    st.markdown(f"<small>Pro: {row['protein']}g | Cal: {row['calories']}</small>", unsafe_allow_html=True)
                                if is_sel: selected_items.append(row)
                        else:
                            # SOLD OUT
                            with st.container(border=True):
                                st.markdown(f"#### ❌ ~~{row['name']}~~")
                                st.error("SOLD OUT")

        show_menu("Breakfast", 0); show_menu("Lunch", 1); show_menu("Snack", 2); show_menu("Dinner", 3)
        
        st.divider()
        if len(selected_items) > 0:
            tot_price = sum(i['price'] for i in selected_items)
            tot_cal = sum(i['calories'] for i in selected_items)
            
            st.subheader("🧾 Your Bill")
            c1, c2, c3 = st.columns(3)
            c1.metric("TOTAL PAY", f"₹ {tot_price}")
            c2.metric("CALORIES USED", f"{tot_cal} / {int(daily_cal)}")
            
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            receipt_text = f"--- MUSCLE & MASALA CAFE ---\nDate: {current_time}\nPhone: {SHOP_PHONE}\nCustomer: {user['name']}\n----------------------------\n"
            for item in selected_items:
                receipt_text += f"{item['name']} | ₹{item['price']}\n"
            receipt_text += f"----------------------------\nTOTAL: ₹{tot_price}\nCALORIES: {tot_cal} kcal\n----------------------------\nThank You!\n"

            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("💾 CONFIRM & PAY", key="pay_btn"):
                    save_order(user['name'], selected_items, tot_price)
                    st.success("Order Saved! Stock Updated.")
                    st.balloons()
            with col_b:
                st.download_button("🖨️ PRINT RECEIPT", data=receipt_text, file_name=f"Bill_{user['name']}.txt")