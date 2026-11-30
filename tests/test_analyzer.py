
import unittest

import geopandas as gpd
from shapely.geometry import box, Polygon

from core.analyzer import analyze_boulders


class TestAnalyzeBoulders(unittest.TestCase):

    def setUp(self):
        # Three polygons: two are one unit apart; the third is isolated.
        self.gdf = gpd.GeoDataFrame(
            {"id": [None, None, None]},
            geometry=[
                box(0, 0, 2, 2),
                box(3, 0, 5, 2),
                box(10, 0, 12, 2),
            ],
            crs="EPSG:3857",
        )

    def test_generates_unique_ids(self):
        result = analyze_boulders(self.gdf)

        self.assertEqual(
            result["boulder_id"].tolist(),
            ["BLD_001", "BLD_002", "BLD_003"],
        )
        self.assertEqual(result["boulder_id"].nunique(), 3)

    def test_calculates_area_and_perimeter(self):
        result = analyze_boulders(self.gdf)

        self.assertAlmostEqual(result.loc[0, "area"], 4.0)
        self.assertAlmostEqual(result.loc[0, "perimeter"], 8.0)

    def test_calculates_edge_to_edge_distance(self):
        result = analyze_boulders(self.gdf)

        self.assertAlmostEqual(
            result.loc[0, "nearest_neighbor_distance"], 1.0
        )
        self.assertAlmostEqual(
            result.loc[1, "nearest_neighbor_distance"], 1.0
        )

    def test_counts_neighbors_within_distance(self):
        result = analyze_boulders(
            self.gdf,
            neighbor_distance=1.0,
        )

        self.assertEqual(
            result["neighbors_within_distance"].tolist(),
            [1, 1, 0],
        )
        self.assertEqual(
            result["isolated"].tolist(),
            [False, False, True],
        )

    def test_flags_invalid_geometry(self):
        invalid_polygon = Polygon([
            (0, 0),
            (2, 2),
            (0, 2),
            (2, 0),
            (0, 0),
        ])

        gdf = gpd.GeoDataFrame(
            {"id": [None]},
            geometry=[invalid_polygon],
            crs="EPSG:3857",
        )

        result = analyze_boulders(gdf)

        self.assertFalse(result.loc[0, "geometry_valid"])
        self.assertTrue(result.loc[0, "measurement_warning"])

    def test_rejects_empty_dataset(self):
        empty_gdf = gpd.GeoDataFrame(
            {"id": []},
            geometry=gpd.GeoSeries([], crs="EPSG:3857"),
            crs="EPSG:3857",
        )

        with self.assertRaisesRegex(ValueError, "no features"):
            analyze_boulders(empty_gdf)

    def test_rejects_missing_crs(self):
        gdf = gpd.GeoDataFrame(
            {"id": [None]},
            geometry=[box(0, 0, 2, 2)],
        )

        with self.assertRaisesRegex(ValueError, "no CRS"):
            analyze_boulders(gdf)

    def test_rejects_negative_neighbor_distance(self):
        with self.assertRaisesRegex(ValueError, "cannot be negative"):
            analyze_boulders(
                self.gdf,
                neighbor_distance=-1.0,
            )


if __name__ == "__main__":
    unittest.main()
