# ZemaxScriptLab

Optical analysis automation tool based on Zemax OpticStudio.

## Features

Run 10 optical analyses with one click via Web UI:

| Button | Function |
|--------|----------|
| MTF Analysis | Modulation Transfer Function |
| Spot Diagram | Spot Diagram Analysis |
| Encircled Energy | Geometric Encircled Energy |
| Field Curvature | Field Curvature & Distortion |
| Diffraction Energy | Diffraction Encircled Energy |
| Huygens PSF | Huygens Point Spread Function |
| Huygens MTF | Huygens Modulation Transfer Function |
| Detector Analysis | Detector Illuminance Analysis |
| Geometric Image | Geometric Image Analysis |
| Imaging Analysis | Imaging Analysis |

## Quick Start

```bash
python -m web.webUI
```

Browser will automatically open http://127.0.0.1:5000

## Requirements

- Zemax OpticStudio
- Python 3.8+
- Flask
- pywin32 (Windows COM)
