# CAMS — Computer Automated Measurement System

CAMS is a command-line computer-vision tool for automatically characterizing additive-manufacturing (AM) samples in images and videos. It detects individual samples, measures their area and aspect ratio, and exports the measurements to CSV for dataset generation and later analysis.

The software was developed during a 2025 DoD HBCU/MI Summer Research Internship at the DEVCOM Army Research Laboratory and documented in the public technical note **ARL-TN-1277**.

## How it works

CAMS processes each selected image or video frame through the following pipeline:

1. Convert the image to grayscale.
2. Apply a 5×5 Gaussian blur.
3. Segment samples using Otsu thresholding.
4. Apply morphological closing with a 5×5 elliptical kernel.
5. Detect and filter external contours.
6. Calculate contour area and aspect ratio.
7. Write measurements to CSV and save debug images.

## Requirements

- Python 3.12 or a compatible version
- Windows, macOS, or Linux

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/YOUR-USERNAME/CAMS.git
cd CAMS
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

```bash
python CLI.py INPUT [options]
```

### Examples

```bash
# Process a single image with the defaults
python CLI.py samples.jpg

# Use a calibrated scale and exclude partial edge samples
python CLI.py samples.tif --scale 350 --min-area 1200 --exclude-edges

# Process one frame every 15 seconds of a video
python CLI.py samples.mp4 --interval 15 --output results --csv results/data.csv

# Process specific video timestamps
python CLI.py samples.mp4 --time-points 0,10,25,30,45

# Process light samples against a dark background
python CLI.py samples.png --dark-background --scale 400
```

### Command-line options

| Option | Purpose | Default |
| --- | --- | --- |
| `INPUT` | Input image or video path | Required |
| `-i`, `--interval SECONDS` | Interval between analyzed video frames | `10` |
| `-t`, `--time-points LIST` | Comma-separated video timestamps | — |
| `-o`, `--output DIRECTORY` | Debug and contour-image directory | `debug/` |
| `--csv PATH` | Measurement CSV path | `contour_stats.csv` |
| `-m`, `--min-area PIXELS` | Minimum accepted contour area | `850` |
| `-s`, `--scale PIXELS_PER_INCH` | Calibration scale | `1` |
| `--exclude-edges` | Exclude contours touching image edges | Off |
| `--dark-background` | Detect light samples on a dark background | Off |

`--interval` and `--time-points` are mutually exclusive.

## Output

The CSV contains one row per detected sample:

| Column | Description |
| --- | --- |
| `label` | Sample and frame identifier |
| `area_sq_in` | Contour area converted using the supplied scale |
| `aspect_ratio` | Major-axis/minor-axis ratio of the fitted ellipse or fallback rectangle |

For every analyzed frame, CAMS also saves grayscale, blurred, thresholded, morphologically closed, and final labeled-contour images. Generated output is ignored by Git by default.

## Capturing suitable images

- Keep samples separated; touching samples may be detected as one contour.
- Use an even, uniform background with strong foreground/background contrast.
- Calibrate `--scale` using a ruler or another known reference under the same camera setup.
- Adjust `--min-area` to reject dust and small artifacts without excluding valid samples.
- Inspect the debug images before beginning a large batch.

## Validation and publication

In the published validation, CAMS measurements differed from Fiji manual measurements by less than 2% for area and less than 4% for aspect ratio. See the full methodology, limitations, figures, and published source listing in:

> Gael Mota, Clara Mock, and Stephen Cluff. *Computer Automated Measurement System (CAMS).* DEVCOM Army Research Laboratory, ARL-TN-1277, September 2025.

- [Official ARL publication page](https://arl.devcom.army.mil/arlreport/arl-tn-1277/)
- Report distribution: **Approved for public release; distribution is unlimited.**

GitHub will also expose machine-readable citation information from [`CITATION.cff`](CITATION.cff).

## Repository status and licensing

This repository reconstructs the published CAMS source listing as usable files and corrects formatting artifacts introduced by the typeset report, such as wrapped strings and indentation. It does not currently assert a separate open-source license. Public-release authorization for the technical note is not necessarily equivalent to an OSI-approved software license.

