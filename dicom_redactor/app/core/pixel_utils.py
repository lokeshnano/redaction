from typing import Optional, Tuple
import numpy as np
import pydicom
from pydicom.dataset import Dataset


class PixelRedactor:
    def __init__(self, method: str = "blackout", burn_annotations: bool = True):
        self.method = method
        self.burn_annotations = burn_annotations

    def redact(self, dataset: Dataset) -> Dataset:
        if "PixelData" not in dataset:
            return dataset

        try:
            pixel_array = dataset.pixel_array

            if self.method == "blackout":
                pixel_array = self._blackout(pixel_array)
            elif self.method == "noise":
                pixel_array = self._add_noise(pixel_array)
            elif self.method == "remove":
                pixel_array = self._remove_pixel_data(pixel_array)

            dataset.PixelData = pixel_array.tobytes()
            dataset.Rows = pixel_array.shape[0]
            dataset.Columns = pixel_array.shape[1]

        except Exception:
            pass

        return dataset

    def _blackout(self, pixel_array: np.ndarray) -> np.ndarray:
        return np.zeros_like(pixel_array)

    def _add_noise(self, pixel_array: np.ndarray) -> np.ndarray:
        noise = np.random.randint(0, 256, pixel_array.shape, dtype=np.uint8)
        if pixel_array.dtype == np.uint16:
            noise = noise.astype(np.uint16) * 256
        return np.clip(pixel_array.astype(np.int32) + noise, 0, 255).astype(np.uint8)

    def _remove_pixel_data(self, pixel_array: np.ndarray) -> np.ndarray:
        return np.zeros((pixel_array.shape[0], pixel_array.shape[1]), dtype=np.uint8)

    def has_pixel_data(self, dataset: Dataset) -> bool:
        return "PixelData" in dataset
