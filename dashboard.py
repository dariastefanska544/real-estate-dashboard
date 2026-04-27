import streamlit as st
import pandas as pd
import glob

st.set_page_config(layout="wide")

st.title("🏙️ Rynek nieruchomości - Warszawa / Gdańsk / Gdynia")

# --- LOAD DATA ---
files = glob.glob("output/*.csv")

@st.cache_data
def load_data():
    dfs = []
    for f in files:
        df = pd.read_csv(f)
        df["source_file"] = f
        dfs.append(df)
    return pd.concat(dfs, ignore_index=True)

df = load_data()

st.sidebar.header("Filtry")

city = st.sidebar.selectbox("Miasto", sorted(df["source_file"].str.extract(r"(warszawa|gdansk|gdynia)")[0].dropna().unique()))
df = df[df["source_file"].str.contains(city)]

layer = st.sidebar.selectbox("Typ", ["lokale", "budynki", "dzialki"])
df = df[df["source_file"].str.contains(layer)]

st.metric("Liczba rekordów", len(df))

# --- BASIC STATS ---
if "tran_cena_brutto" in df.columns:
    st.subheader("Ceny")
    st.write(df["tran_cena_brutto"].describe())

# --- MAP (jeśli masz geometry) ---
if "geometry" in df.columns:
    st.subheader("Mapa (surowe dane)")
    st.write("Geometry są w CSV jako tekst - można później poprawić do GeoDataFrame")

st.dataframe(df.head(200))