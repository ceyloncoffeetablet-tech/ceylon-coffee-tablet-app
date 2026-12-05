import json
from datetime import datetime
from urllib import request, error
import streamlit as st

WEBHOOK_URL = "https://script.google.com/macros/s/AKfycbzrwwE6ItG7T5gZyo_Mzz70t9aNDWu2AePcqGx0lyHJMOok1YoNE50wf1Q6YQ854jT7/exec"
SHEET_NAME = "Invoices"

TEXTS = {
    "en": {
        "title": "Ceylon Coffee Tablet (Pvt) Ltd — POS & Billing",
        "subtitle": "No. 173, Hepana, Pilimathalawa",
        "lang_label": "Language / භාෂාව",
        "customer_name": "Customer / Partner Name",
        "customer_phone": "Phone / Notes",
        "channel": "Order Type",
        "channels": ["Retail (30-Tablet Pack)", "Wholesale / Bulk", "Export / International"],
        "item": "Product",
        "qty": "Quantity (Tablets)",
        "unit_price": "Unit Price (LKR)",
        "add_item": "Add to Bill",
        "cart_empty": "No items in the current bill yet.",
        "clear_cart": "Clear Bill",
        "subtotal": "Subtotal (LKR)",
        "discount": "Discount (LKR)",
        "total": "Grand Total (LKR)",
        "save_bill": "Save Bill to Google Sheets",
        "saving": "Saving bill...",
        "saved_ok": "Bill saved permanently to Google Sheets!",
        "save_err": "Failed to save bill: ",
        "need_url": "Webhook URL is not configured.",
        "invoice_preview": "Invoice Summary",
        "col_item": "Item",
        "col_qty": "Qty",
        "col_price": "Price (LKR)",
        "col_line": "Total (LKR)",
        "remove_last": "Remove Last Item",
    },
    "si": {
        "title": "සිලෝන් කොෆී ටැබ්ලට් (ප්‍රයිවට්) ලිමිටඩ් — POS සහ බිල්පත්",
        "subtitle": "අංක 173, හෑපාන, පිළිමතලාව",
        "lang_label": "භාෂාව / Language",
        "customer_name": "ගනුදෙනුකරුගේ / හවුල්කරුගේ නම",
        "customer_phone": "දුරකථන / සටහන්",
        "channel": "ඇණවුම් වර්ගය",
        "channels": ["සිල්ලර (30-ටැබ්ලට් පැක්)", "තොග / බල්ක්", "අපනයන / ජාත්‍යන්තර"],
        "item": "නිෂ්පාදනය",
        "qty": "ප්‍රමාණය (ටැබ්ලට්)",
        "unit_price": "ඒකක මිල (රු.)",
        "add_item": "බිලට එක් කරන්න",
        "cart_empty": "දැනට බිලට අයිතම එක් කර නැත.",
        "clear_cart": "බිල හිස් කරන්න",
        "subtotal": "උප එකතුව (රු.)",
        "discount": "වට්ටම (රු.)",
        "total": "මුළු එකතුව (රු.)",
        "save_bill": "Google Sheets වෙත සේව් කරන්න",
        "saving": "බිල සේව් වෙමින් පවතී...",
        "saved_ok": "බිල Google Sheets වෙත ස්ථිරව සේව් වුණා!",
        "save_err": "බිල සේව් කිරීමට නොහැකි වුණා: ",
        "need_url": "Webhook URL සකසා නැත.",
        "invoice_preview": "බිල්පත් සාරාංශය",
        "col_item": "අයිතමය",
        "col_qty": "ප්‍රමාණය",
        "col_price": "මිල (රු.)",
        "col_line": "එකතුව (රු.)",
        "remove_last": "අවසන් අයිතමය ඉවත් කරන්න",
    },
}

PRODUCTS = [
    {"en": "Dark Roasted Black Coffee", "si": "ඩාක් රෝස්ටඩ් බ්ලැක් කොෆී", "price": 56.0},
    {"en": "Light Roasted Black Coffee", "si": "ලයිට් රෝස්ටඩ් බ්ලැක් කොෆී", "price": 60.0},
    {"en": "Ginger Coffee Tablet", "si": "ඉඟුරු කොෆී ටැබ්ලට්", "price": 62.0},
    {"en": "Cinnamon Coffee Tablet", "si": "කුරුඳු කොෆී ටැබ්ලට්", "price": 65.0},
    {"en": "Pure Cinnamon Tablet", "si": "පිරිසිදු කුරුඳු ටැබ්ලට්", "price": 65.0},
    {"en": "Kottamalli Tablet (කොත්තමල්ලි)", "si": "කොත්තමල්ලි ටැබ්ලට්", "price": 50.0},
    {"en": "Custom / Other Item", "si": "වෙනත් / විශේෂ අයිතමයක්", "price": 0.0},
]


def post_to_sheet(payload: dict) -> tuple[bool, str]:
    body = json.dumps(payload).encode("utf-8")
    req = request.Request(
        WEBHOOK_URL,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=20) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw)
                if parsed.get("status") == "ok":
                    return True, "OK"
                return False, parsed.get("message", raw)
            except json.JSONDecodeError:
                return True, raw
    except error.HTTPError as e:
        return False, f"HTTP {e.code}: {e.reason}"
    except Exception as e:
        return False, str(e)


st.set_page_config(page_title="Ceylon Coffee POS", page_icon="☕", layout="centered")

if "lang" not in st.session_state:
    st.session_state.lang = "si"
if "cart" not in st.session_state:
    st.session_state.cart = []

lang_choice = st.radio(
    TEXTS[st.session_state.lang]["lang_label"],
    options=["si", "en"],
    format_func=lambda x: "සිංහල" if x == "si" else "English",
    horizontal=True,
    index=0 if st.session_state.lang == "si" else 1,
)
st.session_state.lang = lang_choice
t = TEXTS[st.session_state.lang]

st.title(t["title"])
st.caption(t["subtitle"])

col1, col2 = st.columns(2)
with col1:
    customer_name = st.text_input(t["customer_name"])
with col2:
    customer_phone = st.text_input(t["customer_phone"])

channel = st.selectbox(t["channel"], t["channels"])

st.divider()

product_labels = [p[st.session_state.lang] for p in PRODUCTS]
selected_idx = st.selectbox(t["item"], range(len(PRODUCTS)), format_func=lambda i: product_labels[i])
selected_prod = PRODUCTS[selected_idx]

custom_name = ""
if selected_prod["en"] == "Custom / Other Item":
    custom_name = st.text_input("Item Name / අයිතමයේ නම")

c_qty, c_price = st.columns(2)
with c_qty:
    qty = st.number_input(t["qty"], min_value=1, value=30, step=1)
with c_price:
    default_price = float(selected_prod["price"]) if selected_prod["price"] > 0 else 50.0
    unit_price = st.number_input(t["unit_price"], min_value=0.0, value=default_price, step=1.0)

if st.button(t["add_item"], use_container_width=True, type="primary"):
    final_name = custom_name.strip() if (selected_prod["en"] == "Custom / Other Item" and custom_name.strip()) else selected_prod[st.session_state.lang]
    line_total = round(qty * unit_price, 2)
    st.session_state.cart.append({
        "item": final_name,
        "qty": int(qty),
        "price": float(unit_price),
        "total": line_total,
    })
    st.rerun()

st.divider()
st.subheader(t["invoice_preview"])

if not st.session_state.cart:
    st.info(t["cart_empty"])
else:
    st.table([
        {
            t["col_item"]: row["item"],
            t["col_qty"]: row["qty"],
            t["col_price"]: f"{row['price']:,.2f}",
            t["col_line"]: f"{row['total']:,.2f}",
        }
        for row in st.session_state.cart
    ])

    subtotal = sum(r["total"] for r in st.session_state.cart)
    discount = st.number_input(t["discount"], min_value=0.0, max_value=float(subtotal), value=0.0, step=10.0)
    grand_total = max(0.0, round(subtotal - discount, 2))

    st.write(f"**{t['subtotal']}:** {subtotal:,.2f}")
    st.markdown(f"### {t['total']}: {grand_total:,.2f}")

    b1, b2 = st.columns(2)
    with b1:
        if st.button(t["remove_last"], use_container_width=True):
            st.session_state.cart.pop()
            st.rerun()
    with b2:
        if st.button(t["clear_cart"], use_container_width=True):
            st.session_state.cart = []
            st.rerun()

    if st.button(t["save_bill"], use_container_width=True, type="primary"):
        with st.spinner(t["saving"]):
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            inv_id = "INV-" + datetime.now().strftime("%Y%m%d-%H%M%S")
            items_summary = " | ".join(f"{r['item']} x{r['qty']} @{r['price']}" for r in st.session_state.cart)
            headers = [
                "Timestamp",
                "Invoice ID",
                "Customer",
                "Phone / Notes",
                "Order Type",
                "Items",
                "Subtotal (LKR)",
                "Discount (LKR)",
                "Grand Total (LKR)",
            ]
            row = [
                now_str,
                inv_id,
                customer_name.strip(),
                customer_phone.strip(),
                channel,
                items_summary,
                subtotal,
                discount,
                grand_total,
            ]
            ok, msg = post_to_sheet({"sheet": SHEET_NAME, "headers": headers, "row": row})
        if ok:
            st.success(f"{t['saved_ok']} ({inv_id})")
            st.session_state.cart = []
        else:
            st.error(t["save_err"] + msg)
