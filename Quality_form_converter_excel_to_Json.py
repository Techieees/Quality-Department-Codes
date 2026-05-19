#Python: 3.13
# This code has been written by Florian Demir (Sustainability Data Analyst)
# 

from datetime import datetime
import pandas as pd
import seaborn as sb
import os
from __future__ import annotations
import glob
from typing import Dict, List, Optional, Tuple


input_folder_quality_forms_excel = "C:\Users\FlorianDemir\Desktop\2026_Desktop_February\Quality Department\ACC\Quality_forms\Quality Forms.zip"
output_folder_JSON="C:\Users\FlorianDemir\Desktop\2026_Desktop_February\Quality Department\ACC\Quality Forms\JSON_output_quality_forms_acc"

df = pd.read_excel(input_folder_quality_forms_excel)
df = df.columns.dropna().str()

def create_Json_output():
    try:
        Quality_forms= Quality_forms.merge(create_Json_output)
        if Quality_forms in input_folder_quality_forms_excel:
            try:
                CSA_Forms = pd.read_json(input_folder_quality_forms_excel)
                Electrical_Quality_Forms = pd. read_json(input_folder_quality_forms_excel)
                Mechanical_Quality_Forms = pd.read_json(input_folder_quality_forms_excel)
                Quality_forms_all = CSA_Forms + Electrical_Quality_Forms + Mechanical_Quality_Forms
                Quality_forms_all.merge(input_folder_quality_forms_excel)
            except Exception:
                        return
        else: CSA_Forms not in Quality_forms
        print ("There is no CSA Forms in the Input folder")
    except Exception:
        return


def upload_forms ():
    connection_to_acc = connection_to_acc.connect()
    for connection_to_acc in upload_forms:
        try:
            acc_db = acc_db.astype(str)
            acc_client_secret = acc_client_secret("bf3d010e-6a8d-409f-9660-10d80ca3e23d")
            acc_aps_client_ID = acc_aps_client_ID ("SN8w8P94qPYb45Y3ct4xDdmaeghVKo10cCFNpLRelGNXfKEC")
            acc_client_ID = acc_client_ID("") 
            print("Connection established. We are ready to fly Amigo")
        except Exception:
            return
    else: 
        print("Connection could not be established.")      
    return None


def create_Json_style_questions():
    try:
        Questions_CSA_Forms = pd.read_json(Questions_CSA_Forms)
        if Questions_CSA_Forms in input_folder_quality_forms_excel:
            with create_Json_style_questions:
                pass
            print("Json Style questions has been uploaded to the system")
    except PermissionError: 
        return 

def  check_list_questions():
     check_list_questions= check_list_questions(create_Json_output)
    


