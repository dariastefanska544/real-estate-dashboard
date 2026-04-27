import streamlit as st
from viz import plot_city

st.title("🏙️ Real Estate Dashboard")

city = st.selectbox("Miasto", ["warszawa", "gdynia"])

category = st.selectbox("Typ", ["lokale", "budynki", "dzialki"])

fig = plot_city(city, category)

st.pyplot(fig)