
from pathlib import Path
from datetime import datetime
import geopandas as gpd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "data" / "output"


def generate_report(
    gdf: gpd.GeoDataFrame,
    neighbor_distance: float,
) -> Path:
    """Generate a plain-text quality and analysis report."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_path = OUTPUT_DIR / "analysis_report.txt"

    invalid_count = int((~gdf["geometry_valid"]).sum())
    overlap_count = int(gdf["overlap_detected"].sum())
    isolated_count = int(gdf["isolated"].sum())
    warning_count = int(gdf["measurement_warning"].sum())
    spatial_outlier_count = int(gdf["spatial_outlier"].sum())
    area_outlier_count = int(gdf["spatial_outlier_area"].sum())
    distance_outlier_count = int(gdf["spatial_outlier_distance"].sum())
    crs_warning = bool(gdf["crs_warning"].iloc[0])
    crs_location_warning = bool(
        gdf["crs_location_warning"].iloc[0]
    )

    lines = [
        "BOULDER SPATIAL ANALYSIS REPORT",
        "=" * 36,
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "DATASET SUMMARY",
        "-" * 36,
        f"Total boulders: {len(gdf)}",
        f"Coordinate reference system: {gdf.crs}",
        f"Neighbor search distance: {neighbor_distance}",
        "",
        "QUALITY CHECKS",
        "-" * 36,
        f"CRS warning: {'Yes' if crs_warning else 'No'}",
        (
            "Outside declared CRS area of use: "
            f"{'Yes' if crs_location_warning else 'No'}"
        ),
        f"Invalid geometries: {invalid_count}",
        f"Features flagged for measurement review: {warning_count}",
        f"Features involved in detected overlaps: {overlap_count}",
        f"Isolated boulders: {isolated_count}",
        f"Spatial outliers (combined): {spatial_outlier_count}",
        f"Area outliers: {area_outlier_count}",
        f"Nearest-distance outliers: {distance_outlier_count}",
        "",
        "NOTES",
        "-" * 36,
        "Distances are calculated edge-to-edge between polygon geometries.",
        "Area and perimeter values for invalid geometries need review.",
        "The CRS and geographic location have not been independently verified.",
        "Results should be treated as preliminary until the CRS is confirmed.",
        "",
        "BOULDER DETAILS",
        "-" * 36,
    ]

    for _, row in gdf.iterrows():
        lines.extend([
            f"ID: {row['boulder_id']}",
            f"  Area: {row['area']:.6f}",
            f"  Perimeter: {row['perimeter']:.6f}",
            f"  Nearest edge-to-edge distance: "
            f"{row['nearest_neighbor_distance']:.6f}",
            f"  Neighbors within distance: "
            f"{row['neighbors_within_distance']}",
            f"  Geometry valid: {row['geometry_valid']}",
            f"  Measurement warning: {row['measurement_warning']}",
            f"  Overlap detected: {row['overlap_detected']}",
            f"  Isolated: {row['isolated']}",
            f"  Spatial outlier: {row['spatial_outlier']}",
            f"  Area outlier: {row['spatial_outlier_area']}",
            f"  Distance outlier: {row['spatial_outlier_distance']}",
            "",
        ])

    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path
