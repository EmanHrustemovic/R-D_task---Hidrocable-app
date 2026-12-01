# HidroCable Boulder Analysis

A desktop GIS application for analyzing manually digitized boulder polygons, calculating spatial attributes, identifying potential data quality issues, and exporting enriched spatial data and a summary report.

## 1. Overview

HidroCable Boulder Analysis was developed as part of an R&D developer assessment. The application processes a polygon shapefile containing manually digitized boulder outlines and generates attributes that support spatial analysis and quality control.

The tool provides a graphical interface for loading data, configuring the neighbor search distance, running the analysis, reviewing results, and exporting the enriched dataset.

### Key features

- Load polygon shapefiles.
- Generate unique feature identifiers (`BLD_001`, `BLD_002`, etc.).
- Calculate polygon area and perimeter.
- Calculate nearest-neighbor distance using edge-to-edge polygon distances.
- Count neighboring polygons within a configurable distance.
- Calculate polygon centroid coordinates.
- Identify invalid and empty geometries.
- Detect polygon overlaps.
- Flag potential measurement issues associated with invalid geometries.
- Check the declared CRS and warn when the transformed dataset falls outside its declared area of use.
- Export enriched spatial data to GeoPackage.
- Generate a text-based summary report.
- Display analysis results and quality warnings in a desktop GUI.

## 2. Technology stack

- Python
- PySide6 for the desktop graphical interface
- GeoPandas for geospatial data processing
- Shapely for geometry operations
- Pandas for tabular data handling
- PyProj for coordinate reference system operations

The exact dependency versions are specified in `requirements.txt`.

## 3. Project structure

The application separates the desktop interface, data loading, spatial analysis, exporting, and report generation into focused modules.

```text
HidroCable App/
├── core/
│   ├── analyzer.py
│   ├── data_loader.py
│   ├── exporter.py
│   └── report_generator.py
├── data/
│   ├── input/
│   └── output/
├── tests/
│   └── test_analyzer.py
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

- `main.py` implements the desktop interface and coordinates the application workflow.
- `core/analyzer.py` performs spatial calculations and geometry quality checks.
- `core/data_loader.py` handles loading input spatial data.
- `core/exporter.py` handles exporting the enriched analysis results.
- `core/report_generator.py` creates a text report containing analysis statistics and quality warnings.
- `tests/test_analyzer.py` contains automated unit tests for the analysis module.
- `data/input/` is intended for locally stored input datasets.
- `data/output/` is used for generated output files.
- `requirements.txt` lists the pinned Python dependencies.
- `.gitignore` excludes virtual environments and selected local or generated files from version control.

## 4. Installation

### Prerequisites

- Python 3.10 or a compatible Python version supported by the installed dependencies.
- Git.
- A Windows, Linux, or macOS environment capable of running PySide6.

### Clone the repository

```bash
git clone https://github.com/EmanHrustemovic/R-D_task---Hidrocable-app.git
cd R-D_task---Hidrocable-app
```

### Create a virtual environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell prevents virtual environment activation, consult the Python documentation or use Command Prompt to activate the environment.

### Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Running the application

From the project root, activate the virtual environment and run:

```bash
python main.py
```

### Typical workflow

1. Open the application.
2. Select the input shapefile.
3. Review the detected feature count, geometry types, CRS, and invalid geometry count.
4. Configure the neighbor search distance.
5. Run the analysis.
6. Review the calculated attributes and quality warnings.
7. Export the enriched dataset and summary report to the desired location.

A shapefile consists of multiple associated files, so keep the required sidecar files, such as `.shp`, `.shx`, `.dbf`, and `.prj`, together when selecting or sharing the input dataset.

## 6. Spatial analysis methodology

### Unique identifiers

Each feature receives a generated identifier using a consistent prefix and zero-padded sequence, for example `BLD_001`. This provides a stable identifier within a given analysis run and makes individual features easier to reference in reports.

### Area and perimeter

The application calculates polygon area and perimeter using the geometries and coordinate system provided by the input dataset.

These measurements depend on the correctness of the CRS. Area values should not be interpreted as square metres, nor distances as metres, until the coordinate system and its units have been verified.

### Nearest-neighbor distance

For polygon features, nearest-neighbor distance is calculated as the minimum edge-to-edge distance between a polygon and another polygon, rather than the distance between their centroids.

This is appropriate for evaluating the spatial separation between boulder outlines.

### Neighbor count

The user can configure a distance threshold. For each polygon, the application counts other polygons whose edge-to-edge distance is within that threshold.

The threshold is interpreted in the coordinate units of the input CRS. Its real-world meaning therefore depends on CRS verification.

### Centroid coordinates

Centroid coordinates are calculated for each polygon and stored as separate X and Y attributes. These coordinates are expressed in the input CRS, not automatically in latitude and longitude.

### Geometry validation

The application identifies invalid geometries and flags their measurements for review.

Where geometry repair is needed for spatial comparisons, valid comparison geometries are generated for the relevant operations without automatically replacing the original geometries in the dataset.

This approach helps preserve the source geometry while allowing selected quality checks to proceed. Results involving invalid source geometries should nevertheless be reviewed.

### Overlap detection

The application checks polygon intersections and identifies features involved in detected overlaps. The overlap criterion distinguishes positive-area intersections from simple boundary contact, subject to the implementation's numerical tolerance.

### Spatial outlier detection

The application identifies potential spatial outliers using two statistical checks:

- **Area outliers:** Polygon areas are evaluated using the interquartile range (IQR) method. Values below Q1 − 1.5 × IQR or above Q3 + 1.5 × IQR are flagged.
- **Nearest-distance outliers:** Nearest-neighbor distances are evaluated using the upper IQR threshold, Q3 + 1.5 × IQR. Distances above this threshold are flagged.

A combined spatial outlier flag is set when either check identifies a feature. These flags indicate potential anomalies for review, not confirmed digitization errors. The method is applied when at least four eligible values are available for the relevant check.

### CRS validation

The application checks whether the dataset's declared CRS uses metre units and whether its transformed geographic extent lies within the CRS's declared area of use.

These checks are diagnostic warnings, not proof that a CRS is incorrect. The actual CRS must be confirmed against the dataset's source or author before measurements are treated as authoritative.

## 7. Data quality and assumptions

The application is designed to make uncertainty visible instead of silently treating every input as correct.

Key assumptions and limitations:

- The input is expected to contain polygon geometries.
- Generated identifiers are assigned during analysis and are not guaranteed to remain stable if the feature order changes between runs.
- Spatial distances depend on the CRS and its units.
- Invalid geometries may affect measurements and should be reviewed.
- Overlap detection is based on the implemented geometric intersection criterion.
- A CRS warning indicates that further verification is needed; it does not automatically correct the CRS.
- The application does not independently establish the true geographic location of the source data.

## 8. Outputs

The application supports exporting an enriched spatial dataset in GeoPackage format and generating a text summary report.

The enriched dataset contains generated identifiers, calculated spatial attributes, and quality-control fields. The summary report provides an overview of the analysis, including feature counts, geometry issues, overlap findings, and CRS warnings.

Output files are written to the location selected through the application.

## 9. Testing and validation

The application has been tested using the supplied boulder polygon dataset, which contains 55 polygon features.

The latest analysis reported:

- 55 total features.
- 2 invalid geometries.
- 0 features involved in detected overlaps.
- 0 isolated features in the validation run using a neighbor threshold of 5.0 coordinate units. The desktop GUI currently defaults to 1.0 coordinate unit, so isolation counts may differ depending on the selected threshold.
- A CRS location warning requiring independent verification.

The project includes automated unit tests for the analysis module. The current test suite contains eight tests covering:

- Unique feature identifier generation.
- Area and perimeter calculations.
- Edge-to-edge distance calculations.
- Neighbor counting and isolation detection.
- Invalid geometry flagging.
- Rejection of an empty dataset.
- Rejection of a dataset without a CRS.
- Rejection of a negative neighbor distance.

All eight tests passed in the latest run using:

```bash
python -m unittest discover -s tests -v
```

The GUI workflow, spatial analysis, GeoPackage export, and report generation have also been exercised manually.

These tests cover important analysis behaviors but do not constitute exhaustive validation of every possible input dataset or geometry edge case. The CRS warning remains unresolved until the source coordinate reference system can be independently confirmed.

## 10. Architecture and design decisions

The application separates responsibilities into focused modules:

- **Presentation layer:** `main.py` manages user interaction, parameters, displayed results, and export actions.
- **Analysis layer:** `core/analyzer.py` performs spatial calculations and quality checks independently of the interface.
- **Reporting layer:** `core/report_generator.py` converts analysis findings into a readable summary report.

This separation improves maintainability and makes the analysis logic easier to test independently from the GUI.

GeoPandas and Shapely provide established geospatial operations, reducing the need to implement geometry algorithms from scratch.

The application prioritizes transparent warnings and preservation of source geometries over automatically modifying uncertain spatial data.

## 11. Future improvements

With additional development time, the following improvements would be valuable:

- Expand automated unit tests to cover additional geometry edge cases, CRS validation, overlap detection, and report generation.
- Refine and validate the existing spatial outlier detection using additional datasets and documented statistical criteria.
- Verify the source CRS with the data provider and improve CRS selection and validation workflows.
- Add a map preview and visual highlighting of invalid geometries and overlaps.
- Improve feedback for large datasets through progress indicators and background processing.
- Add more detailed export configuration and validation of output files.
- Expand the report with configurable thresholds, per-feature diagnostics, and additional quality metrics.
- Add continuous integration to run automated tests when changes are pushed.

## 12. License and usage

This project was developed as an R&D developer assessment. Review the repository and assessment requirements before redistributing the code or input dataset.
