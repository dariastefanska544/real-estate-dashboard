import streamlit as st
import pandas as pd
import glob
import pydeck as pdk
from shapely import wkt
import geopandas as gpd

st.set_page_config(layout="wide")

st.title("🏙️ Rynek nieruchomości PL – V2 (GIS Dashboard)")

# -----------------------------
# LOAD DATA
# -----------------------------
@st.cache_data
def load_data():
    files = glob.glob("output/*.csv")

    dfs = []
    for f in files:
        df = pd.read_csv(f)
        df["source"] = f

        # city
        if "warszawa" in f:
            df["city"] = "warszawa"
        elif "gdansk" in f:
            df["city"] = "gdansk"
        elif "gdynia" in f:
            df["city"] = "gdynia"

        # layer
        if "lokale" in f:
            df["layer"] = "lokale"
        elif "budynki" in f:
            df["layer"] = "budynki"
        elif "dzialki" in f:
            df["layer"] = "dzialki"

        dfs.append(df)

    return pd.concat(dfs, ignore_index=True)

df = load_data()

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("Filtry")

city = st.sidebar.selectbox("Miasto", sorted(df["city"].dropna().unique()))
layer = st.sidebar.selectbox("Typ", sorted(df["layer"].dropna().unique()))

df = df[(df["city"] == city) & (df["layer"] == layer)]

st.metric("Liczba rekordów", len(df))

# -----------------------------
# CLEAN PRICE
# -----------------------------
if "tran_cena_brutto" in df.columns:
    df["tran_cena_brutto"] = pd.to_numeric(df["tran_cena_brutto"], errors="coerce")

    st.subheader("📊 Statystyki cen")
    st.dataframe(df["tran_cena_brutto"].describe())

# -----------------------------
# MAPA (PYDECK)
# -----------------------------
st.subheader("🗺️ Mapa transakcji")

if "geometry" in df.columns:

    df = df.dropna(subset=["geometry"])

    # WKT -> geometry
    try:
        df["geometry"] = df["geometry"].apply(wkt.loads)

        gdf = gpd.GeoDataFrame(df, geometry="geometry", crs="EPSG:2180")
        gdf = gdf.to_crs(4326)

        gdf["lon"] = gdf.geometry.centroid.x
        gdf["lat"] = gdf.geometry.centroid.y

        layer_map = pdk.Layer(
            "ScatterplotLayer",
            data=gdf,
            get_position='[lon, lat]',
            get_radius=50,
            get_fill_color=[255, 100, 100],
            pickable=True,
        )

        view_state = pdk.ViewState(
            latitude=gdf["lat"].mean(),
            longitude=gdf["lon"].mean(),
            zoom=10
        )

        st.pydeck_chart(pdk.Deck(layers=[layer_map], initial_view_state=view_state))

    except Exception as e:
        st.warning(f"Mapa nie mogła się wyrenderować: {e}")

# -----------------------------
# CENY HISTOGRAM
# -----------------------------
st.subheader("📈 Rozkład cen")

st.histogram = st.bar_chart(df["tran_cena_brutto"].dropna().sample(min(5000, len(df))))

# -----------------------------
# TOP TRANSAKCJE
# -----------------------------
st.subheader("📌 Przykładowe transakcje")
st.dataframe(df.head(200))