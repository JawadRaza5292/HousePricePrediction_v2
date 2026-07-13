from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

from openpyxl import Workbook

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from collector.config import CONFIG
from collector.database import DatabaseManager
from collector.logger import get_logger
from collector.models import Property


logger = get_logger("exporter")


class PropertyExporter:
    """Export property records into CSV and Excel files."""

    def __init__(self) -> None:
        """Initialize exporter."""

        self.database_manager = DatabaseManager()

        if hasattr(CONFIG, "export_path"):
            self.export_dir = CONFIG.export_path
        else:
            self.export_dir = CONFIG.project_root / "exports"

        self.export_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        logger.info(
            "Exporter initialized: %s",
            self.export_dir
        )


    def export_to_csv(
        self,
        file_name: str
    ) -> str:
        """
        Export all database properties to CSV.
        """

        try:

            properties = (
                self.database_manager.get_all_properties()
            )

            return self._write_csv(
                properties,
                file_name
            )

        except Exception as exc:

            logger.exception(
                "CSV export error: %s",
                exc
            )

            return ""


    def export_to_excel(
        self,
        file_name: str
    ) -> str:
        """
        Export all database properties to Excel.
        """

        try:

            properties = (
                self.database_manager.get_all_properties()
            )

            return self._write_excel(
                properties,
                file_name
            )

        except Exception as exc:

            logger.exception(
                "Excel export error: %s",
                exc
            )

            return ""


    def export_all_properties(
        self
    ) -> dict[str, str]:
        """
        Export all records into CSV and Excel.
        """

        return {

            "csv": self.export_to_csv(
                "properties.csv"
            ),

            "excel": self.export_to_excel(
                "properties.xlsx"
            )

        }


    def export_properties(
        self,
        properties: list[Property]
    ) -> dict[str, str]:
        """
        Export provided property objects.
        """

        return {

            "csv": self._write_csv(
                properties,
                "properties.csv"
            ),

            "excel": self._write_excel(
                properties,
                "properties.xlsx"
            )

        }


    def property_to_dict(
        self,
        property: Property
    ) -> dict[str, Any]:
        """
        Convert Property object to dictionary.
        """

        return property.to_dict()



    def get_export_path(
        self,
        file_name: str
    ) -> Path:
        """
        Create complete export file path.
        """

        return self.export_dir / file_name



    def _write_csv(
        self,
        properties: list[Property],
        file_name: str
    ) -> str:
        """
        Write property data into CSV file.
        """

        export_path = self.get_export_path(
            file_name
        )

        headers = list(
            Property.__dataclass_fields__.keys()
        )


        logger.info(
            "CSV export started"
        )


        with export_path.open(
            "w",
            encoding="utf-8",
            newline=""
        ) as file:


            writer = csv.DictWriter(
                file,
                fieldnames=headers
            )


            writer.writeheader()


            for property_obj in properties:

                data = self.property_to_dict(
                    property_obj
                )

                writer.writerow(
                    {
                        field: data.get(field)
                        for field in headers
                    }
                )


        logger.info(
            "CSV export completed. Records: %s",
            len(properties)
        )


        return str(export_path)



    def _write_excel(
        self,
        properties: list[Property],
        file_name: str
    ) -> str:
        """
        Write property data into Excel file.
        """

        export_path = self.get_export_path(
            file_name
        )


        headers = list(
            Property.__dataclass_fields__.keys()
        )


        logger.info(
            "Excel export started"
        )


        workbook = Workbook()

        worksheet = workbook.active

        worksheet.title = "Properties"


        worksheet.append(
            headers
        )


        for property_obj in properties:

            data = self.property_to_dict(
                property_obj
            )

            worksheet.append(
                [
                    data.get(field)
                    for field in headers
                ]
            )


        workbook.save(
            export_path
        )


        workbook.close()


        logger.info(
            "Excel export completed. Records: %s",
            len(properties)
        )


        return str(export_path)



if __name__ == "__main__":

    exporter = PropertyExporter()


    try:

        csv_result = exporter.export_to_csv(
            "sample_properties.csv"
        )


        excel_result = exporter.export_to_excel(
            "sample_properties.xlsx"
        )


        print(
            "=============================================="
        )

        print(
            "Exporter Module Loaded Successfully"
        )

        print(
            "=============================================="
        )

        print(
            "Export Directory:"
        )

        print(
            exporter.export_dir
        )


        print(
            "CSV Export:"
        )

        print(
            "SUCCESS"
            if csv_result
            else "FAILED"
        )


        print(
            "Excel Export:"
        )

        print(
            "SUCCESS"
            if excel_result
            else "FAILED"
        )


        print(
            "=============================================="
        )


    finally:

        exporter.database_manager.close()