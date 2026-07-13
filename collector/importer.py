from __future__ import annotations

import csv
import sys
from pathlib import Path
from typing import Any

from openpyxl import load_workbook

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from collector.cleaner import PropertyCleaner
from collector.database import DatabaseManager
from collector.logger import get_logger
from collector.models import Property
from collector.validator import PropertyValidator


logger = get_logger("importer")


class PropertyImporter:
    """Import property data from CSV and Excel files into database."""

    def __init__(self) -> None:
        """Initialize importer components."""

        self.database_manager = DatabaseManager()
        self.cleaner = PropertyCleaner()
        self.validator = PropertyValidator()


    def import_file(
        self,
        file_path: str
    ) -> dict[str, int]:
        """
        Import CSV/XLSX file into database.
        """

        logger.info(
            "Import started: %s",
            file_path
        )

        try:

            path = Path(file_path)

            if not path.exists():
                raise FileNotFoundError(file_path)


            if path.suffix.lower() == ".csv":

                records = self.read_csv(
                    str(path)
                )


            elif path.suffix.lower() == ".xlsx":

                records = self.read_excel(
                    str(path)
                )


            else:

                raise ValueError(
                    "Unsupported file format"
                )


            return self.import_records(
                records
            )


        except Exception as exc:

            logger.exception(
                "Import failed: %s",
                exc
            )

            return {

                "total_records": 0,
                "imported": 0,
                "failed": 0,
                "duplicates": 0,

            }


        finally:

            self.database_manager.close()



    def read_csv(
        self,
        file_path: str
    ) -> list[dict[str, Any]]:
        """
        Read CSV records.
        """

        records = []


        try:

            with open(
                file_path,
                "r",
                encoding="utf-8-sig",
                newline=""
            ) as file:


                reader = csv.DictReader(
                    file
                )


                for row in reader:

                    records.append(
                        dict(row)
                    )


            logger.info(
                "CSV records loaded: %s",
                len(records)
            )


        except Exception as exc:

            logger.exception(
                "CSV reading failed: %s",
                exc
            )


        return records



    def read_excel(
        self,
        file_path: str
    ) -> list[dict[str, Any]]:
        """
        Read Excel records.
        """

        records = []


        try:

            workbook = load_workbook(
                file_path,
                read_only=True,
                data_only=True
            )


            sheet = workbook.active


            rows = sheet.iter_rows(
                values_only=True
            )


            headers = next(rows)


            headers = [

                str(header).strip()

                if header

                else ""

                for header in headers

            ]


            for row in rows:


                record = {}


                for index, header in enumerate(headers):

                    record[header] = (

                        row[index]

                        if index < len(row)

                        else None

                    )


                records.append(
                    record
                )


            workbook.close()


            logger.info(
                "Excel records loaded: %s",
                len(records)
            )


        except Exception as exc:

            logger.exception(
                "Excel reading failed: %s",
                exc
            )


        return records



    def row_to_property(
        self,
        row: dict[str, Any]
    ) -> Property:
        """
        Convert dictionary row into Property object.
        """

        return Property(

            house_id=str(
                row.get("house_id") or ""
            ),

            source=str(
                row.get("source") or ""
            ),

            listing_url=str(
                row.get("listing_url") or ""
            ),

            collection_date=str(
                row.get("collection_date") or ""
            ),

            city=str(
                row.get("city") or ""
            ),

            area=str(
                row.get("area") or ""
            ),

            area_sqft=self._safe_float(
                row.get("area_sqft")
            ),

            bedrooms=self._safe_int(
                row.get("bedrooms")
            ),

            bathrooms=self._safe_int(
                row.get("bathrooms")
            ),

            floors=self._safe_int(
                row.get("floors")
            ),

            garage=str(
                row.get("garage") or ""
            ),

            age=self._safe_int(
                row.get("age")
            ),

            furnished=str(
                row.get("furnished") or ""
            ),

            solar_system=str(
                row.get("solar_system") or ""
            ),

            electricity_backup=str(
                row.get("electricity_backup") or ""
            ),

            road_width=self._safe_float(
                row.get("road_width")
            ),

            distance_city=self._safe_float(
                row.get("distance_city")
            ),

            nearby_school=str(
                row.get("nearby_school") or ""
            ),

            nearby_hospital=str(
                row.get("nearby_hospital") or ""
            ),

            nearby_market=str(
                row.get("nearby_market") or ""
            ),

            property_type=str(
                row.get("property_type") or ""
            ),

            house_price=self._safe_float(
                row.get("house_price")
            ),

            latitude=self._safe_float(
                row.get("latitude")
            ),

            longitude=self._safe_float(
                row.get("longitude")
            ),

            description=str(
                row.get("description") or ""
            ),

        )



    def import_records(
        self,
        records: list[dict[str, Any]]
    ) -> dict[str, int]:
        """
        Clean, validate and insert records.
        """

        self.database_manager.create_tables()


        result = {

            "total_records": len(records),

            "imported": 0,

            "failed": 0,

            "duplicates": 0,

        }



        for record in records:


            try:


                property_obj = self.row_to_property(
                    record
                )


                cleaned_property = self.cleaner.clean(
                    property_obj
                )


                validation = self.validator.validate(
                    cleaned_property
                )


                if not validation["valid"]:

                    result["failed"] += 1

                    continue



                inserted = self.database_manager.insert_property(
                    cleaned_property
                )



                if inserted:

                    result["imported"] += 1


                else:

                    result["duplicates"] += 1



            except Exception as exc:


                result["failed"] += 1


                logger.exception(
                    "Record processing failed: %s",
                    exc
                )



        logger.info(
            "Import completed: %s",
            result
        )


        return result



    def _safe_int(
        self,
        value: Any
    ) -> int | None:
        """
        Convert value to integer.
        """

        try:

            if value is None:
                return None


            return int(
                float(
                    str(value).replace(",", "")
                )
            )


        except Exception:

            return None



    def _safe_float(
        self,
        value: Any
    ) -> float | None:
        """
        Convert value to float.
        """

        try:

            if value is None:
                return None


            return float(
                str(value).replace(",", "")
            )


        except Exception:

            return None





if __name__ == "__main__":


    importer = PropertyImporter()


    print(
        "=============================================="
    )

    print(
        "Importer Module Loaded Successfully"
    )

    print(
        "=============================================="
    )


    print(
        "Supported Formats:"
    )

    print(
        "- CSV"
    )

    print(
        "- XLSX"
    )


    print(
        "Database Connection:"
    )


    try:

        importer.database_manager.connect()

        print(
            "SUCCESS"
        )


    except Exception as exc:

        logger.exception(
            "Database connection failed: %s",
            exc
        )

        print(
            "FAILED"
        )


    finally:

        importer.database_manager.close()



    print(
        "=============================================="
    )