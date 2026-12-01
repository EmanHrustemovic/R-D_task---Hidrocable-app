import geopandas as gpd
import pandas as pd
from pandas import DataFrame


def analyze_boulders(
    gdf: gpd.GeoDataFrame,
    neighbor_distance: float = 5.0,
) -> DataFrame:
    """
    Calculate attributes and quality checks for boulder polygons.

    Assumption: coordinates use a projected CRS with metre units.
    Neighbor distances are measured between polygon boundaries.
    Invalid geometries are repaired temporarily for spatial comparisons.
    """

    if gdf.empty:
        raise ValueError("The input dataset contains no features.")

    if gdf.crs is None:
        raise ValueError(
            "The dataset has no CRS. Coordinate units cannot be confirmed."
        )

    if neighbor_distance < 0:
        raise ValueError("Neighbor distance cannot be negative.")

    result = gdf.copy().reset_index(drop=True)

    # Create unique IDs because the source ID column is empty.
    result["boulder_id"] = [f"BLD_{i:03d}" for i in range(1, len(result) + 1)]
    result["id"] = result["boulder_id"]

    # Check whether the source CRS uses metres.
    axis_info = result.crs.axis_info
    uses_metres = (
        result.crs.is_projected
        and len(axis_info) >= 2
        and all(
            abs(axis.unit_conversion_factor - 1.0) < 1e-9
            for axis in axis_info[:2]
        )
    )


    # Calculate polygon properties.
    # Values for invalid geometries are retained for diagnostics,
    # but should not be treated as confirmed measurements.
    result["area"] = result.geometry.area
    result["perimeter"] = result.geometry.length

    result["measurement_warning"] = ~result.geometry.is_valid


    # Centroids are used for neighbour-distance calculations.
    centroids = result.geometry.centroid
    result["centroid_x"] = centroids.x
    result["centroid_y"] = centroids.y

    result["geometry_valid"] = result.geometry.is_valid
    result["geometry_empty"] = result.geometry.is_empty

    # Repair geometries temporarily for spatial comparisons.
    # The original geometry in the result is not replaced.
    comparison_geometries = result.geometry.make_valid()


    # Calculate edge-to-edge distances between polygon geometries.
    # Repaired geometries are used only for spatial comparisons.
    n = len(result)
    distance_matrix = [
        [float("inf")] * n for _ in range(n)
    ]

    for i in range(n):
        geom_i = comparison_geometries.iloc[i]

        if geom_i.is_empty:
            continue

        for j in range(i + 1, n):
            geom_j = comparison_geometries.iloc[j]

            if geom_j.is_empty:
                continue

            try:
                distance = geom_i.distance(geom_j)
                distance_matrix[i][j] = distance
                distance_matrix[j][i] = distance
            except Exception:
                # Leave the distance unknown if comparison fails.
                continue

    nearest_distances = []
    neighbor_counts = []
    isolated_flags = []

    for i in range(n):
        other_distances = [
            distance_matrix[i][j]
            for j in range(n)
            if i != j and distance_matrix[i][j] != float("inf")
        ]

        nearest = (
            min(other_distances)
            if other_distances
            else float("nan")
        )

        count = sum(
            distance_matrix[i][j] <= neighbor_distance
            for j in range(n)
            if i != j
            and distance_matrix[i][j] != float("inf")
        )

        nearest_distances.append(nearest)
        neighbor_counts.append(count)
        isolated_flags.append(count == 0)


    result["nearest_neighbor_distance"] = nearest_distances
    result["neighbors_within_distance"] = neighbor_counts
    result["isolated"] = isolated_flags

    # Detect overlaps between different polygons.
    overlaps = [False] * len(result)

    for i in range(len(result)):
        if comparison_geometries.iloc[i].is_empty:
            continue

        for j in range(i + 1, len(result)):
            if comparison_geometries.iloc[j].is_empty:
                continue

            try:
                intersection = comparison_geometries.iloc[i].intersection(
                    comparison_geometries.iloc[j]
                )
                if intersection.area > 1e-9:
                    overlaps[i] = True
                    overlaps[j] = True
            except Exception:
                # Other geometry checks still remain available.
                continue

    result["overlap_detected"] = overlaps

    # Flag unusually small or large polygons using a simple
    # median-based rule. These are warnings, not proof of errors.
    valid_areas = result.loc[
        result["geometry_valid"] & ~result["geometry_empty"], "area"
    ]
    median_area = valid_areas.median()

    if pd.notna(median_area) and median_area > 0:
        result["unusual_area"] = (
            (result["area"] < median_area / 10)
            | (result["area"] > median_area * 10)
        )
    else:
        result["unusual_area"] = False

    # Detect unusually large or small areas using the IQR method.
    valid_area_mask = result["geometry_valid"] & ~result["geometry_empty"]
    area_values = result.loc[valid_area_mask, "area"].dropna()

    result["spatial_outlier_area"] = False

    if len(area_values) >= 4:
        q1 = area_values.quantile(0.25)
        q3 = area_values.quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        result.loc[area_values.index, "spatial_outlier_area"] = (
            (area_values < lower_bound) | (area_values > upper_bound)
        )

    # Detect unusually large nearest-neighbor distances.
    distance_values = result["nearest_neighbor_distance"].dropna()

    result["spatial_outlier_distance"] = False

    if len(distance_values) >= 4:
        q1 = distance_values.quantile(0.25)
        q3 = distance_values.quantile(0.75)
        iqr = q3 - q1

        upper_bound = q3 + 1.5 * iqr

        result.loc[distance_values.index, "spatial_outlier_distance"] = (
            distance_values > upper_bound
        )

    # Combined flag: a feature is an outlier if either test flags it.
    result["spatial_outlier"] = (
        result["spatial_outlier_area"]
        | result["spatial_outlier_distance"]
    )


    # Check whether the transformed data falls within the CRS area of use.
    # This is a diagnostic warning, not proof that the CRS is incorrect.
    crs_location_warning = True

    if result.crs is not None and result.crs.area_of_use is not None:
        try:
            geographic = result.to_crs("EPSG:4326")
            min_lon, min_lat, max_lon, max_lat = geographic.total_bounds

            west, south, east, north = result.crs.area_of_use.bounds

            crs_location_warning = (
                min_lon < west
                or min_lat < south
                or max_lon > east
                or max_lat > north
            )
        except Exception:
            crs_location_warning = True

    result["crs_uses_metres"] = uses_metres
    result["crs_location_warning"] = crs_location_warning
    result["crs_warning"] = (
        not uses_metres or crs_location_warning
    )


    return result
