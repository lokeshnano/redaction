# DICOM Redactor

A tool for anonymizing DICOM medical imaging files.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m app.main
```

## Configuration

Edit `config.yaml` to customize:
- Input/output directories
- Fields to remove/replace
- Date shifting
- Pixel data redaction
- UID mapping

## Project Structure

```
dicom_redactor/
├── app/
│   ├── core/           # Core redaction logic
│   ├── utils/          # Logger and config utilities
│   └── main.py         # Entry point
├── input/              # Input DICOM files
├── output/             # Redacted output
├── logs/               # Log files
├── config.yaml         # Configuration
└── requirements.txt    # Dependencies
```
