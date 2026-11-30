from pathlib import Path

import geopandas as gpd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "input"
    / "Test_Manually_Picked_Boulders.shp"
)


def load_boulders(file_path: str | Path = INPUT_FILE) -> gpd.GeoDataFrame:

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Shapefile can't be found: {path}\n"
        )

    gdf = gpd.read_file(path)

    if gdf.empty:
        raise ValueError("Shapefile is loaded, but not contain any object.")

    if gdf.geometry.isna().any():
        raise ValueError(
            "Shapefile contains objects without  geometry. "
        )

    return gdf


def inspect_boulders(gdf: gpd.GeoDataFrame) -> None:

    print("\n--- BOULDER DATA SUMMARY ---")
    print(f" Num of objects : {len(gdf)}")
    print(f" Coordinate system (CRS): {gdf.crs}")
    print(f"Columns: {list(gdf.columns)}")
    print(f"Geometry: {gdf.geom_type.value_counts().to_dict()}")
    print(f"Invalid geometry: {(~gdf.geometry.is_valid).sum()}")
    print(f"Empty geometry: {gdf.geometry.is_empty.sum()}")
    print("\n First 5 rows:")
    print(gdf.head())
