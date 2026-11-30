from core.report_generator import generate_report

from core.data_loader import load_boulders
from core.analyzer import analyze_boulders
from core.exporter import export_geopackage


def main() -> None:
    boulders = load_boulders()

    results = analyze_boulders(
        boulders,
        neighbor_distance=5.0,
    )

    print("\n--- ANALYSIS SUMMARY ---")
    print(f"Total boulders: {len(results)}")
    print(f"Invalid geometries: {(~results['geometry_valid']).sum()}")
    print(f"Overlapping boulders: {results['overlap_detected'].sum()}")
    print(f"Isolated boulders: {results['isolated'].sum()}")
    print(f"CRS warning: {results['crs_warning'].iloc[0]}")

    output_path = export_geopackage(results)

    print("\n--- EXPORT RESULT ---")
    print(f"GeoPackage saved to: {output_path}")
    print(f"File exists: {output_path.exists()}")

    report_path = generate_report(
        results,
        neighbor_distance=5.0,
    )

    print("\n--- REPORT RESULT ---")
    print(f"Report saved to: {report_path}")
    print(f"Report exists: {report_path.exists()}")

    print("\n--- FIRST FIVE RESULTS ---")
    columns = [
        "boulder_id",
        "area",
        "perimeter",
        "nearest_neighbor_distance",
        "neighbors_within_distance",
        "geometry_valid",
        "measurement_warning",
        "isolated",
    ]
    print(results[columns].head().to_string(index=False))


if __name__ == "__main__":
    main()
