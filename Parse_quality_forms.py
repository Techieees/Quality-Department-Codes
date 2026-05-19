
# Python 3.10+
# Requirements: pandas, openpyxl
# Purpose: Parse Quality checklist Excel files from a ZIP and export normalized JSON templates.

import io
import json
import os
import re
import zipfile
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import pandas as pd


ZIP_PATH = r"C:\Users\FlorianDemir\Desktop\2026_Desktop_February\Quality Department\ACC\Quality_forms\Quality Forms.zip"  # update if needed
OUTPUT_DIR = r"C:\Users\FlorianDemir\Desktop\2026_Desktop_February\Quality Department\ACC\Quality_forms\JSON_output_quality_forms_acc"


@dataclass
class ChecklistItem:
    line_no: int
    description: str
    section: Optional[str] = None


def _clean_str(x: Any) -> str:
    if pd.isna(x):
        return ""
    return str(x).strip()


def _is_int_like(x: Any) -> bool:
    if pd.isna(x):
        return False
    s = str(x).strip()
    return bool(re.fullmatch(r"\d+", s))


def _find_title(df: pd.DataFrame) -> str:
    for r in range(min(20, df.shape[0])):
        row_vals = [_clean_str(v) for v in df.iloc[r].tolist()]
        joined = " ".join([v for v in row_vals if v])
        if not joined:
            continue
        if "CHECKLIST" in joined.upper():
            return joined.strip()
    return "Untitled Checklist"


def _extract_items(df: pd.DataFrame) -> List[ChecklistItem]:
    items: List[ChecklistItem] = []
    current_section: Optional[str] = None

    for r in range(df.shape[0]):
        c0 = df.iat[r, 0] if df.shape[1] > 0 else None
        c1 = df.iat[r, 1] if df.shape[1] > 1 else None

        s0 = _clean_str(c0)
        s1 = _clean_str(c1)

        if not s0 and not s1:
            continue

        if (not s0) and s1 and len(s1) >= 3:
            alpha = re.sub(r"[^A-Za-z]", "", s1)
            if alpha and alpha.upper() == alpha:
                current_section = s1
                continue

        if _is_int_like(c0) and s1:
            items.append(
                ChecklistItem(
                    line_no=int(str(c0).strip()),
                    description=s1,
                    section=current_section,
                )
            )

    return items


def _build_template_json(file_name: str, title: str, items: List[ChecklistItem]) -> Dict[str, Any]:
    return {
        "source_file": file_name,
        "template_name": title,
        "metadata_fields": [
            {"key": "project", "type": "text"},
            {"key": "project_no", "type": "text"},
            {"key": "location_area", "type": "text"},
            {"key": "drawing_ref", "type": "text"},
            {"key": "plant_system_ref", "type": "text"},
            {"key": "date", "type": "date"},
        ],
        "items": [
            {
                "line_no": it.line_no,
                "section": it.section,
                "question": it.description,
                "response_fields": [
                    {"key": "status", "type": "choice", "choices": ["Yes", "No", "N/A"]},
                    {"key": "correct_and_completed", "type": "boolean"},
                    {"key": "initial", "type": "text"},
                    {"key": "item_date", "type": "date"},
                    {"key": "comments", "type": "text"},
                ],
            }
            for it in items
        ],
    }


def main() -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    if not os.path.exists(ZIP_PATH):
        raise FileNotFoundError(f"ZIP not found: {ZIP_PATH}")

    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        excel_files = [
            n for n in zf.namelist()
            if not n.endswith("/") and n.lower().endswith((".xlsx", ".xls"))
        ]

        exported = 0
        skipped = 0

        for path_in_zip in excel_files:
            try:
                raw = zf.read(path_in_zip)
                xls = pd.ExcelFile(io.BytesIO(raw))
                df = pd.read_excel(io.BytesIO(raw), sheet_name=xls.sheet_names[0], header=None)

                title = _find_title(df)
                items = _extract_items(df)

                if not items:
                    skipped += 1
                    continue

                payload = _build_template_json(
                    file_name=os.path.basename(path_in_zip),
                    title=title,
                    items=items,
                )

                out_name = re.sub(r"[^A-Za-z0-9_\-]+", "_", os.path.splitext(os.path.basename(path_in_zip))[0])
                out_path = os.path.join(OUTPUT_DIR, f"{out_name}.json")

                with open(out_path, "w", encoding="utf-8") as f:
                    json.dump(payload, f, indent=2, ensure_ascii=False)

                exported += 1

            except Exception:
                skipped += 1

        print(f"Done. Exported JSON: {exported}, Skipped: {skipped}")
        print(f"Output folder: {os.path.abspath(OUTPUT_DIR)}")


if __name__ == "__main__":
    main()
