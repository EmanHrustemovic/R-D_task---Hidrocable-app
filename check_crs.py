
from core.data_loader import load_boulders


def main() -> None:
    gdf = load_boulders()

    print("\n--- CRS DIAGNOSTICS ---")
    print("CRS:", gdf.crs)
    print("Coordinate bounds:", gdf.total_bounds)

    if gdf.crs is not None:
        print("CRS name:", gdf.crs.name)
        print("Is projected:", gdf.crs.is_projected)
        print("Area of use:", gdf.crs.area_of_use)

    print("\n--- GEOMETRY SIZE CHECK ---")
    valid = gdf.geometry.is_valid
    valid_gdf = gdf.loc[valid]

    if not valid_gdf.empty:
        print(
            "Area range:",
            valid_gdf.geometry.area.min(),
            "to",
            valid_gdf.geometry.area.max()
        )
        print(
            "Perimeter range:",
            valid_gdf.geometry.length.min(),
            "to",
            valid_gdf.geometry.length.max()
        )

    print("\n--- INVALID FEATURES ---")
    for index, geometry in gdf.loc[~valid].geometry.items():
        print(f"Feature {index}: {geometry.is_valid}")

    print("\n--- GEOGRAPHIC LOCATION CHECK ---")

    if gdf.crs is not None:
        try:
            geographic = gdf.to_crs("EPSG:4326")
            print(
                "Geographic bounds (lon, lat):",
                geographic.total_bounds
            )

            centroid = geographic.geometry.iloc[0].centroid
            print(
                "First feature centroid (lon, lat):",
                centroid.x,
                centroid.y
            )

        except Exception as exc:
            print("CRS transformation failed:", exc)


    print("\n--- SOURCE DATA CHECK ---")
    print("First five IDs:")
    print(gdf["id"].head().to_list())

    print("\nGeometry types:")
    print(gdf.geometry.geom_type.value_counts().to_dict())

    print("\nFirst feature original coordinates:")
    print(gdf.geometry.iloc[0].bounds)


if __name__ == "__main__":
    main()
