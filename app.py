import streamlit as st
import requests
from datetime import datetime

# ----------------------------------
# CEYLON COFFEE TABLET MANAGEMENT
# ----------------------------------

API_URL = "https://script.google.com/macros/s/AKfycbwlwpoX9Zjxn1gkJZyqQzu85id-qvifN8mYRZ6uyaEicqm8n7P4eXmgxlN2gIz2k8gm/exec"

st.set_page_config(
    page_title="Ceylon Coffee Tablet | Management",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------
# DESIGN
# ----------------------------------

st.markdown("""
<style>
.stApp {
    background: #f5f6f2;
}
section[data-testid="stSidebar"] {
    background: #172c24;
}
section[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    font-size: 30px;
    font-weight: 800;
    color: #173c2c;
}
.sub-title {
    color: #777;
    font-size: 14px;
}
.metric-box {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e6e9e4;
}
</style>
""", unsafe_allow_html=True)


# ----------------------------------
# API FUNCTIONS
# ----------------------------------

def get_data(action):

    try:
        response = requests.get(
            API_URL,
            params={"action": action},
            timeout=30
        )

        return response.json()

    except Exception as e:
        st.error(f"Database connection error: {e}")
        return {"ok": False}


def post_data(action, data):

    try:
        response = requests.post(
            API_URL,
            json={
                "action": action,
                "data": data
            },
            timeout=30
        )

        return response.json()

    except Exception as e:
        st.error(f"Save error: {e}")
        return {"ok": False}


# ----------------------------------
# SIDEBAR
# ----------------------------------

st.sidebar.markdown("# ☕ CCT")
st.sidebar.markdown("### BUSINESS MANAGEMENT")

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Products",
        "Sales",
        "Inventory",
        "Production",
        "Finance",
        "Customers",
        "Suppliers",
        "Reports",
        "Settings"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Ceylon Coffee Tablet (Pvt) Ltd.")
st.sidebar.caption("Management System v1.0")


# ----------------------------------
# DASHBOARD
# ----------------------------------

if menu == "Dashboard":

    st.markdown(
        '<div class="main-title">Business Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sub-title">Your business overview</div>',
        unsafe_allow_html=True
    )

    result = get_data("dashboard")

    if result.get("ok"):

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric(
                "Today's Revenue",
                f"Rs. {result.get('todayRevenue', 0):,.2f}"
            )

        with c2:
            st.metric(
                "Monthly Revenue",
                f"Rs. {result.get('monthlyRevenue', 0):,.2f}"
            )

        with c3:
            st.metric(
                "Monthly Expenses",
                f"Rs. {result.get('monthlyExpenses', 0):,.2f}"
            )

        c4, c5, c6 = st.columns(3)

        with c4:
            st.metric(
                "Estimated Monthly Profit",
                f"Rs. {result.get('estimatedMonthlyProfit', 0):,.2f}"
            )

        with c5:
            st.metric(
                "Total Sales",
                result.get("totalSalesCount", 0)
            )

        with c6:
            st.metric(
                "Low Stock Products",
                result.get("lowStockProducts", 0)
            )

        st.markdown("---")
        st.subheader("Business Overview")

        st.info(
            "Your Ceylon Coffee Tablet management system "
            "is connected to Google Sheets."
        )

    else:
        st.error("Unable to load dashboard data.")


# ----------------------------------
# PRODUCT MANAGEMENT
# ----------------------------------

elif menu == "Products":

    st.title("📦 Product Management")

    tab1, tab2 = st.tabs([
        "Product List",
        "Add New Product"
    ])

    with tab1:

        result = get_data("products")

        if result.get("ok"):

            products = result.get("data", [])

            if products:
                st.dataframe(
                    products,
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info("No products added yet.")

        else:
            st.error("Unable to load products.")

    with tab2:

        st.subheader("Create New Product")

        with st.form("new_product"):

            product_name = st.text_input("Product Name")

            category = st.selectbox(
                "Category",
                [
                    "Coffee Tablet",
                    "Cinnamon Coffee",
                    "Ginger Coffee",
                    "Other"
                ]
            )

            variant = st.text_input(
                "Product Variation",
                placeholder="Example: Dark Roasted Black Coffee"
            )

            unit = st.selectbox(
                "Unit",
                ["Tablet", "Bottle", "Pack", "Box", "Other"]
            )

            c1, c2 = st.columns(2)

            with c1:
                selling_price = st.number_input(
                    "Selling Price (LKR)",
                    min_value=0.0,
                    step=10.0
                )

            with c2:
                cost_price = st.number_input(
                    "Cost Price (LKR)",
                    min_value=0.0,
                    step=10.0
                )

            c3, c4 = st.columns(2)

            with c3:
                opening_stock = st.number_input(
                    "Opening Stock",
                    min_value=0,
                    step=1
                )

            with c4:
                reorder_level = st.number_input(
                    "Minimum Stock Level",
                    min_value=0,
                    step=1
                )

            submitted = st.form_submit_button(
                "SAVE PRODUCT",
                use_container_width=True
            )

            if submitted:

                if not product_name.strip():
                    st.error("Please enter product name.")

                elif selling_price <= 0:
                    st.error("Please enter a valid selling price.")

                else:

                    product_data = {
                        "ProductName": product_name,
                        "Category": category,
                        "Variant": variant,
                        "Unit": unit,
                        "SellingPrice": selling_price,
                        "CostPrice": cost_price,
                        "OpeningStock": opening_stock,
                        "CurrentStock": opening_stock,
                        "ReorderLevel": reorder_level,
                        "Status": "Active",
                        "CreatedAt": datetime.now().isoformat()
                    }

                    result = post_data(
                        "saveProduct",
                        product_data
                    )

                    if result.get("ok"):
                        st.success("Product saved successfully!")
                        st.rerun()

                    else:
                        st.error(
                            result.get("message", "Product save failed.")
                        )


# ----------------------------------
# OTHER MODULES
# ----------------------------------

else:

    st.title(f"☕ {menu}")

    st.info(
        f"{menu} module will be developed "
        "and connected to the central database in the next stage."
    )
