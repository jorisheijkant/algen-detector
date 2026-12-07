import openpyxl

SHEETS = {
    "bloom": {"name": "Bloei", "start": "Begin", "end": "Eind"},
    "no_bloom": {"name": "Geen bloei (referentie)", "start": "Rustig van", "end": "Rustig tot"},
}
TARGET_COLUMN = "Suggestie beelddatum (midden)"


def read_periods(spreadsheet_path: str) -> list[dict]:
    workbook = openpyxl.load_workbook(spreadsheet_path, data_only=True)
    return [
        period
        for label, columns in SHEETS.items()
        for period in _read_sheet(workbook[columns["name"]], label, columns)
    ]


def _read_sheet(sheet, label: str, columns: dict) -> list[dict]:
    header, *rows = sheet.iter_rows(values_only=True)
    records = [dict(zip(header, row)) for row in rows]
    return [
        {
            "location": record["Locatie"],
            "label": label,
            "start_date": record[columns["start"]].date(),
            "end_date": record[columns["end"]].date(),
            "target_date": record[TARGET_COLUMN].date(),
        }
        for record in records
        if record["Locatie"]
    ]
