from pathlib import Path
from collections import defaultdict
import pydicom
from pydicom.errors import InvalidDicomError


class DICOMStudyLoader:
    def __init__(self, folder_path: str):
        self.folder_path = Path(folder_path)
        self.studies = defaultdict(lambda: defaultdict(list))
        self.errors = []

    def load(self):
        print("Loading DICOM studies from:", self.folder_path)
        if not self.folder_path.exists():
            raise FileNotFoundError(f"{self.folder_path} not found")

        for file in self.folder_path.rglob("*"):
            if not file.is_file() or file.suffix.lower() != ".dcm":
                continue

            try:
                ds = pydicom.dcmread(file, force=True)

                study_uid = getattr(ds, "StudyInstanceUID", None)
                # print(f"Processing file: {file.name}, Study UID: {study_uid}")
                series_uid = getattr(ds, "SeriesInstanceUID", None)
                # print(f"Processing file: {file.name}, Series UID: {series_uid}")

                if not study_uid or not series_uid:
                    self.errors.append((file.name, "Missing UID"))
                    continue

                # Validate pixel data existence
                if "PixelData" not in ds:
                    self.errors.append((file.name, "No Pixel Data"))
                    continue

                self.studies[study_uid][series_uid].append({
                    "path": file,
                    "dataset": ds
                })

            except InvalidDicomError:
                self.errors.append((file.name, "Invalid DICOM"))
            except Exception as e:
                self.errors.append((file.name, str(e)))

        return self.studies

    def summary(self):
        total_studies = len(self.studies)
        # print(f"Total studies loaded: {self.studies}")
        total_series = sum(len(s) for s in self.studies.values())
        # print(f"Total series loaded: {self.studies}")
        total_images = sum(
            len(images)
            for study in self.studies.values()
            for images in study.values()
        )
        print(f"Total images loaded: {total_images}")

        return {
            "studies": total_studies,
            "series": total_series,
            "images": total_images,
            "errors": len(self.errors)
        }