import requests
import pandas as pd
from datetime import datetime
import numpy as np

def fetch_api():#function to fetch data from url 
  
    All_Data = []

    url = "  https://earthquake.usgs.gov/fdsnws/event/1/query"

    end_year = datetime.now().year 
    start_year= datetime.now().year-5

    for year in range(start_year,end_year+1):#Iteration of Month to retrive small batches of data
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
            
            if(response.status_code !=200):#to notify error while retriving response
                print(f"Error : for the date of {start_date} and the error code is{response.status_code}")
                continue       
            try:   
                data = response.json()
                                
            except requests.exceptions.RequestException as e:
                print("Error : ",e) #to show error in response
                continue
#Fetching each features in separate from retrived response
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
        df = pd.DataFrame(All_Data)#Framed the response features in Data Frame
  
    # Convert numeric columns
    numeric_cols = df.select_dtypes(include=np.number).columns
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].median())#Replace Null Values using Median of a feature
    print(df.isnull().sum())

    # Convert text columns
    text_cols = df.select_dtypes(include='object').columns
    for col in text_cols:
        if not df[col].mode().empty:
            df[col] = df[col].fillna(df[col].mode()[0])#Replace Null Values using Mode of a feature 
    print(df.isnull().sum())

    return df


