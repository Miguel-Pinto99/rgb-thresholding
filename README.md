# RGB-Thresholding

[![CI](https://github.com/dr-pintas/rgb-thresholding/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-pintas/rgb-thresholding/actions/workflows/tests.yml)
[![CodeQL](https://github.com/dr-pintas/rgb-thresholding/actions/workflows/codeql.yml/badge.svg)](https://github.com/dr-pintas/rgb-thresholding/actions/workflows/codeql.yml)
[![Python](https://img.shields.io/badge/Python-3.13+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?logo=opencv&logoColor=white)](https://opencv.org/)
[![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?logo=ruff&logoColor=black)](https://docs.astral.sh/ruff/)

## Description

A simple Python application that lets users select thresholding values with sliders, on a webcam feed or a local image, and save them to a JSON file. This tool is useful for experimenting with different thresholding techniques in real-time, aiding in computer vision projects.

![Screenshot 2024-10-19 180124](https://github.com/user-attachments/assets/5f4915c0-57ad-49ad-afc8-56396e191ad3)

## Features

- Adjustable thresholding values using sliders
- Supports input from webcam or local image
- Supports two color models (HSV and RGB)
- Runs without a webcam: it falls back to a bundled image
- Command line options, to use it in scripts

## Example

The sliders pick the blue squares of the bundled image. The mask is on the left and the result on the right:

![Slider window with the mask and the selected blue squares](docs/window.png)

The same image with other saved limits, using `apply-limits` (HSV):

| Original | Green (H 35-85) | Blue (H 86-125) | Pink, purple and dark red (H 130-179) |
| --- | --- | --- | --- |
| ![Color squares](src/rgb_thresholding/resources/colors.png) | ![Green squares only](docs/green.png) | ![Blue squares only](docs/blue.png) | ![Pink, purple and dark red squares only](docs/pink.png) |

In all three, S and V go from 80 to 255.

## Tools and Libraries
This project utilizes the following tools and libraries:

- **OpenCV**: An open-source computer vision and machine learning software library. [OpenCV Documentation](https://docs.opencv.org/)
- **UV**: A Python package and project manager. [UV Documentation](https://docs.astral.sh/uv/getting-started/installation/)
- **pre-commit**: A framework for managing and maintaining multi-language pre-commit hooks. [pre-commit Documentation](https://pre-commit.com)

## Usage
1. Clone the repository:
    ```bash
    git clone https://github.com/dr-pintas/rgb-thresholding.git
    ```

2. Install UV:
    ```bash
    pip install uv
    ```

3. Navigate to the project directory:
    ```bash
    cd rgb-thresholding
    ```

4. Run the script:
    ```bash
    uv run rgb-thresholding
    ```

5. Select the image source and the color representation. To skip this window, use `--webcam` or `--image photo.png`, with `--mode HSV` if needed.

    ![image](https://github.com/user-attachments/assets/02ebef1d-a829-4abb-a22b-ba54b2ea3bb2)

6. A window will open displaying the webcam feed or the chosen image. Use the sliders to select your desired thresholding limits and then press 'w'. The limits are saved to `limits.json` in the folder you run the command from. Without a webcam, or if no image is selected, the bundled sample [`colors.png`](src/rgb_thresholding/resources/colors.png) is used.

7. Apply limits to an image:
    ```bash
    uv run apply-limits photo.png --output result.png
    ```

    Without `--output` the result opens in a window. Without an image, the bundled `colors.png` is used. Without a `limits.json`, the bundled [sample limits](src/rgb_thresholding/resources/limits.json) are used.

## Instructions

```
w- write limits to json file
q- Load last saved limits
m/n- Change to HSV/RGB representation
e- exit
```

## Command line

| Command | What it does |
| --- | --- |
| `uv run rgb-thresholding` | Asks for the source and color model in a window |
| `uv run rgb-thresholding --image photo.png --mode HSV` | Opens an image directly |
| `uv run rgb-thresholding --webcam` | Opens the webcam directly |
| `uv run apply-limits photo.png` | Shows the image with the saved limits applied |
| `uv run apply-limits photo.png --output result.png` | Saves the result to a file |

Add `--help` to see every option.

## Development

```bash
uv sync
uv run pytest --cov
uv run mypy .
uv run pre-commit run --all-files
```

## CI/CD

Every pull request runs lint and format checks (Ruff), type checks (mypy), tests on Linux and Windows, a smoke test with real windows, a dependency audit and CodeQL. Dependabot updates the dependencies every month, and a `v*` tag runs the tests again and then publishes a GitHub Release.
