import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


def create_required_directories(base_dir):
    """Create the dataset directory structure required for the project."""
    folders = [
        os.path.join(base_dir, "dataset"),
        os.path.join(base_dir, "dataset", "raw_data"),
        os.path.join(base_dir, "dataset", "cleaned_data"),
        os.path.join(base_dir, "dataset", "final_data"),
    ]

    for folder in folders:
        os.makedirs(folder, exist_ok=True)


def create_workbook(workbook_path):
    """Create and format the Excel workbook with city worksheets and headers."""
    workbook = Workbook()
    default_sheet = workbook.active
    workbook.remove(default_sheet)

    cities = [
        "Nawabshah",
        "Karachi",
        "Hyderabad",
        "Sukkur",
        "Larkana",
        "Mirpurkhas",
        "Khairpur",
        "Jacobabad",
    ]

    headers = [
        "House_ID",
        "Source",
        "Listing_URL",
        "Collection_Date",
        "City",
        "Area",
        "Area_sqft",
        "Bedrooms",
        "Bathrooms",
        "Floors",
        "Garage",
        "Age",
        "Furnished",
        "Solar_System",
        "Electricity_Backup",
        "Road_Width",
        "Distance_City",
        "Nearby_School",
        "Nearby_Hospital",
        "Nearby_Market",
        "Property_Type",
        "House_Price",
    ]

    header_fill = PatternFill(fill_type="solid", fgColor="1F4E78")
    header_font = Font(bold=True, color="FFFFFF")
    header_alignment = Alignment(horizontal="center", vertical="center")
    thin_border = Border(
        left=Side(style="thin", color="000000"),
        right=Side(style="thin", color="000000"),
        top=Side(style="thin", color="000000"),
        bottom=Side(style="thin", color="000000"),
    )

    for city in cities:
        sheet = workbook.create_sheet(title=city)
        sheet.append(headers)
        sheet.freeze_panes = "A2"

        for cell in sheet[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = thin_border

        for column_cells in sheet.columns:
            max_length = 0
            for cell in column_cells:
                if cell.value is not None:
                    max_length = max(max_length, len(str(cell.value)))
            adjusted_width = min(max_length + 2, 40)
            sheet.column_dimensions[column_cells[0].column_letter].width = adjusted_width

    workbook.save(workbook_path)


def main():
    """Run the dataset template creation process."""
    base_dir = os.path.dirname(os.path.abspath(__file__))

    print("==================================================")
    print("House Price Prediction System Version 2.0")
    print("Dataset Template Generator")
    print("==================================================")

    print("Creating folders...")
    create_required_directories(base_dir)

    print("Creating Excel workbook...")
    workbook_path = os.path.join(base_dir, "dataset", "raw_data", "Real_House_Data_Sindh.xlsx")
    create_workbook(workbook_path)

    print("Creating worksheets...")
    print("Formatting workbook...")
    print("Saving workbook...")

    print("Dataset Template Created Successfully!")
    print()
    print("Workbook Location:")
    print("dataset/raw_data/Real_House_Data_Sindh.xlsx")


if __name__ == "__main__":
    main()
