
# Python 3.10+
# Requirements: requests
# Purpose: Upload normalized JSON templates to ACC Forms (stub).

import json
import os
from glob import glob
from typing import Dict, Any
import requests

TEMPLATES_DIR = r"C:\Users\FlorianDemir\Desktop\2026_Desktop_February\Quality Department\ACC\Quality_forms\JSON_output_quality_forms_acc"

ACC_CLIENT_ID = os.getenv("ACC_CLIENT_ID", "SN8w8P94qPYb45Y3ct4xDdmaeghVKo10cCFNpLRelGNXfKEC")
ACC_CLIENT_SECRET = os.getenv("ACC_CLIENT_SECRET", "BZKaGJFz9UQb83CJnZ0TbZvVVy6I7clw3bQ6THoAgT0UGW1McQLjsnpBWGo246Ma")
ACC_AUTH_URL = "https://developer.api.autodesk.com/authentication/v2/token"
ACC_PROJECT_ID = os.getenv("ACC_PROJECT_ID", "QS-001")

ACC_SCOPES = os.getenv("ACC_SCOPES", "data:read data:write")


def get_access_token() -> str:
    payload = {
        "grant_type": "client_credentials",
        "client_id": ACC_CLIENT_ID,
        "client_secret": ACC_CLIENT_SECRET,
        "scope": ACC_SCOPES,
    }

    resp = requests.post(ACC_AUTH_URL, data=payload, timeout=30)
    resp.raise_for_status()
    return resp.json()["access_token"]


def upload_template(token: str, template_json: Dict[str, Any]) -> Dict[str, Any]:
    url = f"https://developer.api.autodesk.com/REPLACE_ME/forms/v1/projects/{ACC_PROJECT_ID}/templates"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    resp = requests.post(url, headers=headers, json=template_json, timeout=60)
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    token = get_access_token()

    files = sorted(glob(os.path.join(TEMPLATES_DIR, "*.json")))
    if not files:
        raise RuntimeError("No JSON templates found.")

    for fp in files:
        with open(fp, "r", encoding="utf-8") as f:
            template_json = json.load(f)

        try:
            upload_template(token, template_json)
            print(f"Uploaded: {os.path.basename(fp)}")
        except requests.HTTPError as e:
            print(f"Failed: {os.path.basename(fp)} -> {e.response.text}")


if __name__ == "__main__":
    main()
