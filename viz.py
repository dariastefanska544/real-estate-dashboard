from pathlib import Path
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt

BASE = Path(__file__).parent


def plot_city(city: str, category: str = "lokale"):
    file_path = BASE / "output" / f"{city}_{category}.csv"
    df = pd.read_csv(file_path)

    geom_col = None
    for c in df.columns:
        if "geom" in c.lower():
            geom_col = c
            break

    if geom_col is None:
        raise ValueError(f"Brak geometrii w {city}")

    df = df.dropna(subset=[geom_col])

    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.GeoSeries.from_wkt(df[geom_col]),
        crs="EPSG:2180"
    )

    fig, ax = plt.subplots(figsize=(10, 10))
    gdf.plot(ax=ax, markersize=1, alpha=0.3)

    ax.set_title(f"{city.capitalize()} - {category}")
    ax.set_axis_off()

    return fig