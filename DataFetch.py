import requests
# import csv
import pandas as pd
from datetime import datetime
import numpy as np
# import os

#from dateutil.relativedelta import relativedelta

# if os.path.exists(All_Data.csv):
#     df = pd.read_csv(All_Data.csv)
#     if not df.empty:
#         print("Loaded from CSV ✅")
#         # return df
# else:
#     print("Fetching from API 🌍")
#     df = fetch_api()
#     df = pd.read_csv(All_Data.csv)
#     # df.to_csv(file_path, index=False)
#     # return df

def fetch_api():
  
    All_Data = []

    url = "  https://earthquake.usgs.gov/fdsnws/event/1/query"

    end_year = datetime.now().year 
    start_year= datetime.now().year-5

    for year in range(start_year,end_year+1):
        for month in range(1,13):
            start_date = f"{year}-{month:02d}-01"
            if(month) == 12:
                end_date = f"{year+1}-01-01"
            else:
                end_date = f"{year}-{month+1:02d}-01"

            param={
                "starttime" : start_date,
                "endtime" : end_date,
                "minmagnitude" : 3,
                "format" : "geojson",
                }
            response = requests.get(url,params=param)
            
            if(response.status_code !=200):
                print(f"Error : for the date of {start_date} and the error code is{response.status_code}")
                continue       
            try:   
                data = response.json()
                #print(json.dumps(data, indent=4))
                                
            except requests.exceptions.RequestException as e:
                print("Error : ",e)
                continue

            for f in data["features"]:
                p = f["properties"]
                g = f["geometry"]["coordinates"]
                All_Data.append({
                    "id" : f.get("id"),
                    "time" : pd.to_datetime(p.get("time"),unit = "ms"),
                    "updated" : pd.to_datetime(p.get("updated"),unit = "ms"),
                    "latitude" : g[1] if g else None,
                    "longitude" : g[0] if g else None,
                    "depth_km" : g[2] if g else None,
                    "mag" :  p.get("mag"),
                    "magType" : p.get("magType"),
                    "place" : p.get("place"),
                    "status": p.get("status"),
                    "alert" : p.get("alert"),
                    "tsunami" : p.get("tsunami"),
                    "sig" : p.get("sig"),
                    "felt" : p.get("felt"),
                    "cdi" : p.get("cdi"),
                    "mmi" : p.get("mmi"),
                    "net" : p.get("net"),
                    "nst" : p.get("nst"),
                    "code" : p.get("code"),
                    "dmin" : p.get("dmin"),
                    "rms" : p.get("rms"),
                    "gap" : p.get("gap"),
                    "types" : p.get("types"),
                    "ids" : p.get("ids"),
                    "sources" : p.get("sources"),
                    "type" : p.get("type")
                })
        df = pd.DataFrame(All_Data)
  
    # Convert numeric columns
    numeric_cols = df.select_dtypes(include=np.number).columns
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].mean())
    print(df.isnull().sum())

    # Convert text columns
    text_cols = df.select_dtypes(include='object').columns
    for col in text_cols:
        if not df[col].mode().empty:
            df[col] = df[col].fillna(df[col].mode()[0])
    print(df.isnull().sum())

    return df


