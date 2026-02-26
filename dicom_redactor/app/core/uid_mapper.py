import hashlib
import uuid
from typing import Dict, Optional
import pydicom
from pydicom.dataset import Dataset


class UidMapper:
    def __init__(self, map_uids: bool = True, preserve_structure: bool = True):
        self.map_uids = map_uids
        self.preserve_structure = preserve_structure
        self.uid_map: Dict[str, str] = {}

    def get_mapping(self, original_uid: str) -> str:
        if not self.map_uids:
            return original_uid

        if original_uid in self.uid_map:
            return self.uid_map[original_uid]

        new_uid = self._generate_uid(original_uid)
        self.uid_map[original_uid] = new_uid
        return new_uid

    def _generate_uid(self, original_uid: str) -> str:
        if self.preserve_structure and "." in original_uid:
            parts = original_uid.split(".")
            if len(parts) > 1:
                suffix = str(uuid.uuid4().int)[:8]
                return ".".join(parts[:-1] + [suffix])

        hash_suffix = hashlib.sha256(original_uid.encode()).hexdigest()[:16]
        return f"2.25.{hash_suffix}"

    def process_dataset(self, dataset: Dataset) -> Dataset:
        if not self.map_uids:
            return dataset

        uid_fields = [
            "SOPInstanceUID",
            "StudyInstanceUID",
            "SeriesInstanceUID",
            "ReferencedStudyInstanceUID",
        ]

        for field in uid_fields:
            if field in dataset and dataset[field].value:
                original = str(dataset[field].value)
                dataset[field].value = self.get_mapping(original)

        return dataset

    def get_map(self) -> Dict[str, str]:
        return self.uid_map.copy()
