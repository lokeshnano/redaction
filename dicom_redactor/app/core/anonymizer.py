from typing import Dict, List, Optional, Set
import pydicom
from pydicom.dataset import Dataset
from pydicom.dataelem import DataElement


class Anonymizer:
    def __init__(self, config: Dict):
        self.remove_fields = set(config.get("remove_fields", []))
        self.replace_fields = config.get("replace_fields", {})
        self.date_shift_fields = set(config.get("date_shift_fields", []))

    def anonymize(self, dataset: Dataset) -> Dataset:
        self._remove_fields(dataset)
        self._replace_fields(dataset)
        return dataset

    def _remove_fields(self, dataset: Dataset):
        for field in self.remove_fields:
            if field in dataset:
                delattr(dataset, field)

    def _replace_fields(self, dataset: Dataset):
        for field, value in self.replace_fields.items():
            if field in dataset:
                dataset[field].value = value

    def get_fields_to_shift(self) -> Set[str]:
        return self.date_shift_fields
