
from pathlib import Path
import geopandas as gpd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_ROOT / "data" / "output"


def export_geopackage(
    gdf: gpd.GeoDataFrame,
    filename: str = "boulder_analysis.gpkg",
) -> Path:
    """Export analyzed boulder polygons to a GeoPackage file."""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / filename

    if output_path.suffix.lower() != ".gpkg":
        raise ValueError("Output filename must end with .gpkg")

    gdf.to_file(
        output_path,
        layer="boulder_analysis",
        driver="GPKG",
    )

    return output_path
