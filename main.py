import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFileDialog,
    QMessageBox,
)

from core.data_loader import load_boulders
from core.analyzer import analyze_boulders

from core.exporter import export_geopackage
from core.report_generator import generate_report
import shutil

class HidroCableApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("HidroCable - Boulder Analysis")
        self.resize(950, 700)

        self.boulders = None
        self.results = None
        self.input_path = None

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

        self.status_label = QLabel("No dataset loaded.")
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet(
            "padding: 12px; background-color: #f0f0f0;"
        )

        self.results_label = QLabel("Analysis has not been run yet.")
        self.results_label.setWordWrap(True)
        self.results_label.setStyleSheet(
            "padding: 12px; background-color: #e8f3e8;"
        )

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addSpacing(15)
        layout.addWidget(self.load_button)
        layout.addWidget(self.analyze_button)
        layout.addWidget(self.export_button)
        layout.addWidget(self.status_label)
        layout.addWidget(self.results_label)
        layout.addStretch()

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
            self.results = analyze_boulders(
                self.boulders,
                neighbor_distance=5.0,
            )

            total = len(self.results)
            invalid = int((~self.results["geometry_valid"]).sum())
            overlaps = int(self.results["overlap_detected"].sum())
            isolated = int(self.results["isolated"].sum())
            warnings = int(self.results["measurement_warning"].sum())

            mean_area = self.results.loc[
                self.results["geometry_valid"]
                & ~self.results["geometry_empty"],
                "area",
            ].mean()

            self.results_label.setText(
                "ANALYSIS RESULTS\n\n"
                f"Total boulders: {total}\n"
                f"Invalid geometries: {invalid}\n"
                f"Features flagged for measurement review: {warnings}\n"
                f"Features involved in overlaps: {overlaps}\n"
                f"Isolated boulders: {isolated}\n"
                f"Mean area of valid polygons: "
                f"{mean_area:.4f} square coordinate units\n\n"
                "Note: Confirm the CRS before interpreting measurements "
                "as real-world distances or areas."
            )

            self.export_button.setEnabled(True)

        except Exception as exc:
            QMessageBox.critical(
                self,
                "Analysis Error",
                f"Analysis could not be completed:\n\n{exc}",
            )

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
                neighbor_distance=5.0,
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
