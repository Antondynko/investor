import streamlit as st

from app.ui import chat, portfolio

st.set_page_config(page_title="Investor", layout="wide")

page = st.sidebar.radio("Раздел", ["Портфель", "Чат"])

if page == "Портфель":
    portfolio.render()
else:
    chat.render()
