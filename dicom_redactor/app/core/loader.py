import os
from pathlib import Path
from typing import List, Optional
import pydicom
from pydicom import dcmread
from pydicom.dataset import Dataset


class DicomLoader:
    def __init__(
        self, input_dir: str, recursive: bool = True, file_pattern: str = "*.dcm"
    ):
        self.input_dir = Path(input_dir)
        self.recursive = recursive
        self.file_pattern = file_pattern

    def load_file(self, filepath: str) -> Optional[Dataset]:
        try:
            return dcmread(filepath, force=True)
        except Exception as e:
            return None

    def load_directory(self) -> List[Dataset]:
        datasets = []
        pattern = "**/*.dcm" if self.recursive else "*.dcm"

        for filepath in self.input_dir.glob(pattern):
            ds = self.load_file(str(filepath))
            if ds is not None:
                datasets.append(ds)

        return datasets

    def get_file_paths(self) -> List[Path]:
        pattern = "**/*.dcm" if self.recursive else "*.dcm"
        return list(self.input_dir.glob(pattern))
