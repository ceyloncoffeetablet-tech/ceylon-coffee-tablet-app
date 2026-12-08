import streamlit as st
import streamlit.components.v1 as components
import requests
import json
import os

# ==========================================
# CEYLON COFFEE TABLET
# BUSINESS MANAGEMENT SYSTEM
# ==========================================

st.set_page_config(
    page_title="Ceylon Coffee Tablet Management",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==========================================
# GOOGLE SHEETS API
# ==========================================

API_URL = "https://script.google.com/macros/s/AKfycbwlwpoX9Zjxn1gkJZyqQzu85id-qvifN8mYRZ6uyaEicqm8n7P4eXmgxlN2gIz2k8gm/exec"


def check_database():

    try:

        response = requests.get(
            API_URL,
            params={"action": "health"},
            timeout=30
        )

        response.raise_for_status()

        return response.json()

    except Exception as error:

        return {
            "ok": False,
            "message": str(error)
        }


# ==========================================
# CUSTOM CSS
# ==========================================

st.markdown("""
<style>

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    visibility: hidden;
}

.block-container {
    padding: 0 !important;
    max-width: 100% !important;
}

iframe {
    border: none !important;
}

.stApp {
    background: #f4f6f2;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# DATABASE STATUS
# ==========================================

database = check_database()

# ==========================================
# LOAD HTML INTERFACE
# ==========================================

HTML_FILE = "index.html"

if os.path.exists(HTML_FILE):

    with open(
        HTML_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        html_code = file.read()

    components.html(
        html_code,
        height=1100,
        scrolling=True
    )

else:

    st.error(
        "index.html file not found. "
        "Please check your GitHub repository."
    )


# ==========================================
# DEVELOPMENT STATUS
# ==========================================

if not database.get("ok"):

    st.warning(
        "Database connection could not be verified. "
        "Please check Google Apps Script deployment."
    )
