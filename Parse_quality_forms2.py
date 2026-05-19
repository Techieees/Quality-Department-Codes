# Python 3.10+
# Requirements: pandas, openpyxl
# Purpose: Parse Quality checklist Excel files from ZIP and export normalized JSON templates
# with correct category-based naming (CQ / MQ / EQ) and numbering.

import io
import json
import os
import re
import zipfile
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import pandas as pd


ZIP_PATH = r"C:\Users\FlorianDemir\Desktop\2026_Desktop_February\Quality Department\ACC\Quality_forms\Quality Forms.zip"

BASE_OUTPUT_DIR = r"C:\Users\FlorianDemir\Desktop\2026_Desktop_February\Quality Department\ACC\Quality_forms\JSON_output_quality_forms_acc"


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
    return bool(re.fullmatch(r"\d+", str(x).strip()))


def _find_title(df: pd.DataFrame) -> str:
    for r in range(min(20, df.shape[0])):
        vals = [_clean_str(v) for v in df.iloc[r].tolist()]
        joined = " ".join(v for v in vals if v)
        if "CHECKLIST" in joined.upper():
            return joined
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

        if not s0 and s1 and s1.isupper():
            current_section = s1
            continue

        if _is_int_like(c0) and s1:
            items.append(
                ChecklistItem(
                    line_no=int(str(c0)),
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
                    {"key": "correct_and_completed", "type": "choice", "choices": ["Yes", "No"]},
                    {"key": "initial", "type": "text"},
                    {"key": "item_date", "type": "date"},
                    {"key": "comments", "type": "text"},
                ],
            }
            for it in items
        ],
    }


def main() -> None:
    if not os.path.exists(ZIP_PATH):
        raise FileNotFoundError(ZIP_PATH)

    os.makedirs(BASE_OUTPUT_DIR, exist_ok=True)

    counters = {"CQ": 0, "MQ": 0, "EQ": 0}

    with zipfile.ZipFile(ZIP_PATH, "r") as zf:
        excel_files = [
            n for n in zf.namelist()
            if n.lower().endswith((".xlsx", ".xls")) and not n.endswith("/")
        ]

        for path_in_zip in excel_files:
            path_upper = path_in_zip.upper()

            if "CSA" in path_upper:
                prefix = "CQ"
                out_dir = os.path.join(BASE_OUTPUT_DIR, "CSA_Forms")
            elif "MECHANICAL" in path_upper:
                prefix = "MQ"
                out_dir = os.path.join(BASE_OUTPUT_DIR, "Mechanical_Forms")
            elif "ELECTRICAL" in path_upper:
                prefix = "EQ"
                out_dir = os.path.join(BASE_OUTPUT_DIR, "Electrical_Forms")
            else:
                continue

            os.makedirs(out_dir, exist_ok=True)

            try:
                raw = zf.read(path_in_zip)
                df = pd.read_excel(io.BytesIO(raw), header=None)

                title = _find_title(df)
                items = _extract_items(df)

                if not items:
                    continue

                payload = _build_template_json(
                    file_name=os.path.basename(path_in_zip),
                    title=title,
                    items=items,
                )

                counters[prefix] += 1
                seq = f"{counters[prefix]:03d}"

                base_name = os.path.splitext(os.path.basename(path_in_zip))[0]
                base_name = re.sub(r"[_\- ]?XXX$", "", base_name, flags=re.IGNORECASE)
                safe_name = re.sub(r"[^A-Za-z0-9_\-]+", "_", base_name)

                out_name = f"{prefix}{seq}_{safe_name}.json"
                out_path = os.path.join(out_dir, out_name)

                with open(out_path, "w", encoding="utf-8") as f:
                    json.dump(payload, f, indent=2, ensure_ascii=False)

            except Exception as e:
                print(f"Skipped {path_in_zip}: {e}")

    print("Done.")
    print("CSA:", counters["CQ"])
    print("Mechanical:", counters["MQ"])
    print("Electrical:", counters["EQ"])
    print("Output root:", BASE_OUTPUT_DIR)


if __name__ == "__main__":
    main()
