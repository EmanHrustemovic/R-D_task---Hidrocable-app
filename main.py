
import sys
from pathlib import Path
import shutil

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QDoubleSpinBox,
    QFormLayout,
)

from core.data_loader import load_boulders
from core.analyzer import analyze_boulders
from core.exporter import export_geopackage
from core.report_generator import generate_report


class HidroCableApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("HidroCable - Boulder Analysis")
        self.resize(1200, 800)

        self.boulders = None
        self.results = None
        self.input_path = None
        self.neighbor_distance = 1.0

        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)

        title = QLabel("HidroCable Boulder Analysis")
        title.setStyleSheet(
            "font-size: 24px; font-weight: bold; padding: 10px;"
        )

        description = QLabel(
            "Load, inspect and analyze spatial data containing boulder polygons."
        )
        description.setWordWrap(True)

        self.load_button = QPushButton("Load Shapefile")
        self.load_button.setMinimumHeight(40)
        self.load_button.clicked.connect(self.load_shapefile)

        self.analyze_button = QPushButton("Run Analysis")
        self.analyze_button.setMinimumHeight(40)
        self.analyze_button.setEnabled(False)
        self.analyze_button.clicked.connect(self.run_analysis)

        self.export_button = QPushButton("Export Results")
        self.export_button.setMinimumHeight(40)
        self.export_button.setEnabled(False)
        self.export_button.clicked.connect(self.export_results)

        self.distance_input = QDoubleSpinBox()
        self.distance_input.setRange(0.01, 1000000.0)
        self.distance_input.setValue(1.0)
        self.distance_input.setDecimals(2)
        self.distance_input.setSingleStep(1.0)

        distance_layout = QFormLayout()
        distance_layout.addRow(
            "Neighbor distance (coordinate units):",
            self.distance_input,
        )
        self.status_label = QLabel("No dataset loaded.")
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet(
            "padding: 10px; background-color: #f0f0f0;"
        )

        self.results_label = QLabel("Analysis has not been run yet.")
        self.results_label.setWordWrap(True)
        self.results_label.setStyleSheet(
            "padding: 10px; background-color: #e8f3e8;"
        )

        self.results_table = QTableWidget()
        self.results_table.setColumnCount(10)
        self.results_table.setHorizontalHeaderLabels([
            "Boulder ID",
            "Area",
            "Perimeter",
            "Nearest Neighbor",
            "Neighbors",
            "Geometry Valid",
            "Isolated",
            "Spatial Outlier",
            "Area Outlier",
            "Distance Outlier",
        ])
        self.results_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.results_table.horizontalHeader().setStretchLastSection(True)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setSortingEnabled(True)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addWidget(self.load_button)
        layout.addWidget(self.analyze_button)
        layout.addWidget(self.export_button)
        layout.addLayout(distance_layout)
        layout.addWidget(self.status_label)
        layout.addWidget(self.results_label)
        layout.addWidget(QLabel("INDIVIDUAL BOULDER RESULTS"))
        layout.addWidget(self.results_table)

        self.setCentralWidget(central_widget)

    def load_shapefile(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Boulder Shapefile",
            "",
            "Shapefile (*.shp)",
        )

        if not file_path:
            return

        try:
            boulders = load_boulders(file_path)

            self.boulders = boulders
            self.results = None
            self.input_path = Path(file_path)

            geometry_types = boulders.geom_type.value_counts().to_dict()
            invalid_count = int((~boulders.geometry.is_valid).sum())
            crs_text = str(boulders.crs) if boulders.crs else "Not defined"

            self.status_label.setText(
                f"DATASET INFORMATION\n\n"
                f"File: {self.input_path.name}\n"
                f"Number of features: {len(boulders)}\n"
                f"Geometry types: {geometry_types}\n"
                f"CRS: {crs_text}\n"
                f"Invalid geometries: {invalid_count}"
            )

            self.results_label.setText(
                "Dataset loaded. Click 'Run Analysis' to analyze the data."
            )
            self.results_table.setRowCount(0)

            self.analyze_button.setEnabled(True)
            self.export_button.setEnabled(False)

        except Exception as exc:
            QMessageBox.critical(
                self,
                "Loading Error",
                f"Could not load the selected dataset:\n\n{exc}",
            )

    def run_analysis(self):
        if self.boulders is None:
            QMessageBox.warning(
                self,
                "No Dataset",
                "Please load a shapefile first.",
            )
            return

        try:
            self.neighbor_distance = self.distance_input.value()

            self.results = analyze_boulders(
                self.boulders,
                neighbor_distance=self.neighbor_distance,
            )

            total = len(self.results)
            invalid = int((~self.results["geometry_valid"]).sum())
            overlaps = int(self.results["overlap_detected"].sum())
            isolated = int(self.results["isolated"].sum())
            warnings = int(self.results["measurement_warning"].sum())
            spatial_outliers = int(self.results["spatial_outlier"].sum())
            area_outliers = int(self.results["spatial_outlier_area"].sum())
            distance_outliers = int(
                self.results["spatial_outlier_distance"].sum()
            )

            valid_areas = self.results.loc[
                self.results["geometry_valid"]
                & ~self.results["geometry_empty"],
                "area",
            ]
            mean_area = valid_areas.mean()

            crs_warning = bool(self.results["crs_warning"].iloc[0])
            crs_location_warning = bool(
                self.results["crs_location_warning"].iloc[0]
            )

            message = (
                "ANALYSIS RESULTS\n\n"
                f"Total boulders: {total}\n"
                f"Invalid geometries: {invalid}\n"
                f"Features flagged for measurement review: {warnings}\n"
                f"Features involved in overlaps: {overlaps}\n"
                f"Isolated boulders: {isolated}\n"
                f"Spatial outliers: {spatial_outliers}\n"
                f"Area outliers: {area_outliers}\n"
                f"Distance outliers: {distance_outliers}\n"
                f"Mean area of valid polygons: "
                f"{mean_area:.4f} square coordinate units\n\n"
            )

            if crs_warning:
                message += (
                    "CRS WARNING: The CRS or its units need verification.\n"
                )

            if crs_location_warning:
                message += (
                    "WARNING: The dataset falls outside the declared "
                    "CRS area of use. This does not prove the CRS is "
                    "incorrect. Verify the source CRS before interpreting "
                    "measurements as real-world distances or areas."
                )
            else:
                message += (
                    "Note: Confirm the CRS before interpreting measurements "
                    "as real-world distances or areas."
                )

            self.results_label.setText(message)

            self.populate_results_table()
            self.export_button.setEnabled(True)

        except Exception as exc:
            QMessageBox.critical(
                self,
                "Analysis Error",
                f"Analysis could not be completed:\n\n{exc}",
            )

    def populate_results_table(self):
        columns = [
            ("boulder_id", "Boulder ID"),
            ("area", "Area"),
            ("perimeter", "Perimeter"),
            ("nearest_neighbor_distance", "Nearest Neighbor"),
            ("neighbors_within_distance", "Neighbors"),
            ("geometry_valid", "Geometry Valid"),
            ("isolated", "Isolated"),
            ("spatial_outlier", "Spatial Outlier"),
            ("spatial_outlier_area", "Area Outlier"),
            ("spatial_outlier_distance", "Distance Outlier"),
        ]

        self.results_table.setSortingEnabled(False)
        self.results_table.setRowCount(len(self.results))

        for row_index, (_, row) in enumerate(self.results.iterrows()):
            for column_index, (field, _) in enumerate(columns):
                value = row[field]

                if isinstance(value, float):
                    display_value = f"{value:.4f}"
                else:
                    display_value = str(value)

                item = QTableWidgetItem(display_value)
                self.results_table.setItem(
                    row_index,
                    column_index,
                    item,
                )

        self.results_table.setSortingEnabled(True)

    def export_results(self):
        if self.results is None:
            QMessageBox.warning(
                self,
                "No Results",
                "Please run the analysis before exporting.",
            )
            return

        output_dir = QFileDialog.getExistingDirectory(
            self,
            "Select Export Folder",
        )

        if not output_dir:
            return

        try:
            output_path = Path(output_dir)

            gpkg_path = export_geopackage(
                self.results,
                filename="boulder_analysis.gpkg",
            )

            report_path = generate_report(
                self.results,
                neighbor_distance=self.neighbor_distance,
            )

            destination_gpkg = output_path / "boulder_analysis.gpkg"
            destination_report = output_path / "analysis_report.txt"

            if gpkg_path.resolve() != destination_gpkg.resolve():
                shutil.copy2(gpkg_path, destination_gpkg)

            if report_path.resolve() != destination_report.resolve():
                shutil.copy2(report_path, destination_report)

            QMessageBox.information(
                self,
                "Export Successful",
                "Analysis results exported successfully!\n\n"
                f"GeoPackage:\n{destination_gpkg}\n\n"
                f"Report:\n{destination_report}",
            )

        except Exception as exc:
            QMessageBox.critical(
                self,
                "Export Error",
                f"Could not export the results:\n\n{exc}",
            )


def main():
    app = QApplication(sys.argv)

    window = HidroCableApp()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
