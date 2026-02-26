import sys
import argparse
from pathlib import Path
from typing import List

from pydicom import dcmread
from pydicom.dataset import Dataset
from pydicom.filewriter import dcmwrite

from app.core.loader import DicomLoader
from app.core.anonymizer import Anonymizer
from app.core.uid_mapper import UidMapper
from app.core.date_shift import DateShifter
from app.core.pixel_utils import PixelRedactor
from app.utils.config import Config
from app.utils.logger import Logger


class DicomRedactor:
    def __init__(self, config_path: str = "config.yaml"):
        Config.load(config_path)
        self.logger = Logger.get_logger(config=Config.get_section("logging"))

        self.input_config = Config.get_section("input")
        self.output_config = Config.get_section("output")
        self.redaction_config = Config.get_section("redaction")
        self.uid_config = Config.get_section("uid")

        self.loader = DicomLoader(
            self.input_config.get("directory", "input"),
            self.input_config.get("recursive", True),
            self.input_config.get("file_pattern", "*.dcm"),
        )

        self.anonymizer = Anonymizer(self.redaction_config)
        self.uid_mapper = UidMapper(
            self.uid_config.get("map_uids", True),
            self.uid_config.get("preserve_structure", True),
        )
        self.date_shifter = DateShifter()

        pixel_config = self.redaction_config.get("pixel_redaction", {})
        self.pixel_redactor = (
            PixelRedactor(
                method=pixel_config.get("method", "blackout"),
                burn_annotations=pixel_config.get("burned_annotations", True),
            )
            if pixel_config.get("enabled", False)
            else None
        )

    def process_file(self, input_path: Path, output_path: Path) -> bool:
        try:
            dataset = dcmread(input_path, force=True)

            dataset = self.anonymizer.anonymize(dataset)

            date_fields = self.anonymizer.get_fields_to_shift()
            if date_fields:
                dataset = self.date_shifter.process_dataset(dataset, date_fields)

            dataset = self.uid_mapper.process_dataset(dataset)

            if self.pixel_redactor and self.pixel_redactor.has_pixel_data(dataset):
                dataset = self.pixel_redactor.redact(dataset)

            output_path.parent.mkdir(parents=True, exist_ok=True)
            dcmwrite(output_path, dataset, write_like_original=False)

            self.logger.info(f"Processed: {input_path} -> {output_path}")
            return True

        except Exception as e:
            self.logger.error(f"Error processing {input_path}: {e}")
            return False

    def run(self) -> None:
        self.logger.info("Starting DICOM redaction...")

        file_paths = self.loader.get_file_paths()
        self.logger.info(f"Found {len(file_paths)} DICOM files")

        output_dir = Path(self.output_config.get("directory", "output"))
        preserve_structure = self.output_config.get("preserve_structure", True)

        success_count = 0
        fail_count = 0

        for input_path in file_paths:
            if preserve_structure:
                relative = input_path.relative_to(self.loader.input_dir)
                output_path = output_dir / relative
            else:
                output_path = output_dir / input_path.name

            if self.process_file(input_path, output_path):
                success_count += 1
            else:
                fail_count += 1

        self.logger.info(
            f"Redaction complete: {success_count} succeeded, {fail_count} failed"
        )


def main():
    parser = argparse.ArgumentParser(description="DICOM Redactor")
    parser.add_argument(
        "-c", "--config", default="config.yaml", help="Config file path"
    )
    args = parser.parse_args()

    try:
        redactor = DicomRedactor(args.config)
        redactor.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
