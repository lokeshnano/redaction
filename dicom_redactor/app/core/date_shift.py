import random
from datetime import datetime, timedelta
from typing import Dict, Optional
import pydicom
from pydicom.dataset import Dataset


class DateShifter:
    def __init__(self, shift_range_days: int = 365, seed: Optional[int] = None):
        self.shift_range_days = shift_range_days
        self.date_shift_map: Dict[str, int] = {}

        if seed is not None:
            random.seed(seed)

    def get_shift_for_patient(self, patient_id: str) -> int:
        if patient_id not in self.date_shift_map:
            self.date_shift_map[patient_id] = random.randint(
                -self.shift_range_days, self.shift_range_days
            )
        return self.date_shift_map[patient_id]

    def shift_date(self, date_value: str, shift_days: int) -> str:
        try:
            if isinstance(date_value, str) and len(date_value) == 8:
                dt = datetime.strptime(date_value, "%Y%m%d")
                dt += timedelta(days=shift_days)
                return dt.strftime("%Y%m%d")
        except ValueError:
            pass
        return date_value

    def process_dataset(self, dataset: Dataset, fields: set) -> Dataset:
        patient_id = str(dataset.get("PatientID", ""))
        shift = self.get_shift_for_patient(patient_id)

        for field in fields:
            if field in dataset and dataset[field].value:
                dataset[field].value = self.shift_date(str(dataset[field].value), shift)

        return dataset

    def get_shift_map(self) -> Dict[str, int]:
        return self.date_shift_map.copy()
