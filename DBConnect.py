import pandas as pd
from sqlalchemy import create_engine,inspect, text
from DataFetch import fetch_api
import streamlit as st
#******************************************
#               DB Connect
# *****************************************

DB_Host = "localhost"
DB_User = "root"
DB_Passcode = "12345"
DB_Name = "EarthQuakeUSGI"

Engine = create_engine(f"mysql+pymysql://{DB_User}:{DB_Passcode}@{DB_Host}/{DB_Name}")

# *****************************************
#Fetching Data from API at first time only
# ***************************************
inspector = inspect(Engine)
if not inspector.has_table("earthquakes"):
   df = fetch_api()
   print("Data Retrived Successfully")
   #********************************************
   # Insert DataFrame into Table First time only
   #********************************************
   df.to_sql(
        name="earthquakes",      # Table name
        con=Engine,
        if_exists="append",      # or "replace"
        index=False
    )
   print("Data Stroed in DB Successfully")

   # *****************************************
   # SQL Queries Stroing as a Dictionary
   # *****************************************

Queries = {

   "1. Top 10 strongest earthquakes (mag)" :    
   """
   SELECT id,place,mag,depth_km,time
   FROM earthquakes
   ORDER BY mag DESC
   LIMIT 10
   """,

   "2. Top 10 deepest earthquakes (depth_km)" :
   """
   SELECT id,place,mag,depth_km,time
   FROM earthquakes
   ORDER BY depth_km DESC
   LIMIT 10
   """,

   "3. Shallow earthquakes < 50 km and mag > 7.5":
   """
   SELECT id,place,mag,depth_km,time
   FROM earthquakes
   WHERE depth_km < 50 AND mag > 7.5
   """,

   "5. Average magnitude per magnitude type (magType)":
   """
   SELECT magType,AVG(mag) AS Average_Mag
   FROM earthquakes
   GROUP BY magType
   """,

   "6. Year with most earthquakes" : """
   SELECT YEAR(time) AS Time,count(*) AS EQ_Count
   FROM earthquakes
   GROUP BY YEAR(Time)
   ORDER BY EQ_Count DESC
   LIMIT 1; """,

   
   "7. Month with highest number of earthquakes" : """
   SELECT 
   MONTH(time) AS Month_No,
   MONTHNAME(time) AS Month_Name,count(*) AS EQ_Count
   FROM earthquakes
   GROUP BY MONTH(time),MONTHNAME(time)
   ORDER BY EQ_Count DESC
   LIMIT 1; """,
      
   "8. Day of week with most earthquakes." : """
   SELECT DAYNAME(time) AS Time,count(*) AS EQ_Count
   FROM earthquakes
   GROUP BY DAYNAME(Time)
   ORDER BY EQ_Count DESC
   LIMIT 1; """,

   "9. Count of earthquakes per hour of day." : """
   SELECT HOUR(time) AS HOUR_OF_THE_DAY, count(*) AS EQ_COUNT
   FROM earthquakes
   GROUP BY HOUR(time)
   ORDER BY HOUR_OF_THE_DAY;""",

   "10. Most active reporting network (net)" : """
   SELECT net, COUNT(*) AS total_earthquakes
   FROM earthquakes
   GROUP BY net
   ORDER BY total_earthquakes DESC
   LIMIT 1;""",

   "11.  Top 5 places with highest casualties":"""
   SELECT place,MAX(felt) AS casualties
   FROM earthquakes
   GROUP BY place
   ORDER BY casualties DESC
   LIMIT 5;   
   """,

   "13.  Average economic loss by alert level." : """
   SELECT 
    alert,
    AVG(sig) AS avg_sig,
    AVG(mag) AS avg_mag,
    AVG(mmi) AS avg_mmi
    FROM earthquakes
    WHERE alert IS NOT NULL
    GROUP BY alert
    ORDER BY avg_sig DESC;
   """,

   "14.Count of reviewed vs automatic earthquakes (status)." : """
   SELECT status ,COUNT(*) AS count_value
   FROM earthquakes
   GROUP BY status;""",

   "15.  Count by earthquake type (type)" : """
   SELECT type, COUNT(*) AS count_value
   FROM earthquakes
   GROUP BY type""",   

   "16.  Number of earthquakes by data type (types)" : """
   SELECT types, COUNT(*) AS count_value
   FROM earthquakes
   GROUP BY types""",

   "18.  Events with high station coverage (nst > threshold)." : """
   SELECT id,place,nst
   FROM earthquakes
   WHERE nst > 20""",#Consider 20 as threshold

   "19.  Number of tsunamis triggered per year." : """
   SELECT YEAR(time) AS year,
   COUNT(*) AS total_events
   FROM earthquakes
   GROUP BY YEAR(time)
   ORDER BY year; """,

   "20.  Count earthquakes by alert levels" : """
   SELECT alert AS Alert_Level,COUNT(*) AS Alert_Count
   FROM earthquakes
   GROUP BY alert; """,

   "21.top 5 countries with the "
   "highest average magnitude of earthquakes in the past 10 years " : """
   SELECT place,AVG(mag) AS average_magnitude
   FROM earthquakes
   GROUP BY place
   ORDER BY average_magnitude DESC
   LIMIT 5;""",

   "22.Find countries that have experienced "
   "both shallow and deep earthquakes within the same month" : """
   SELECT id,place,depth_km
   FROM earthquakes
   WHERE depth_km < 70 OR depth_km >300;
   """,

   "23.Compute the year-over-year growth rate "
   "in the total number of earthquakes globally":"""
   SELECT Year(time),type , Count(*) AS EarthQuake_Count_On_The_Year
   FROM earthquakes
   WHERE type = 'earthquake'
   GROUP BY Year(time); """,

   "27.Find the average magnitude difference between "
   "earthquakes with tsunami alerts and those without." : """
   SELECT 
   AVG(CASE WHEN tsunami = 1 THEN mag END) AS EQ_with_Tusnami_Alerts,
   AVG(CASE WHEN tsunami = 0 THEN mag END) AS EQ_without_Tusnami_Alerts,
   AVG(CASE WHEN tsunami = 1 THEN mag END)
   -
   AVG(CASE WHEN tsunami = 0 THEN mag END) AS Difference
   FROM earthquakes;
   """,

   "28. Using the gap and rms columns, "
   "identify events with the lowest data reliability (highest average error margins). " : """
   SELECT id,mag,gap,rms,
   (gap + rms) AS error_score
   FROM earthquakes
   ORDER BY error_score DESC
   LIMIT 10;
   """,
   "30. Determine the regions with the highest"
   "frequency of deep-focus earthquakes (depth > 300 km) ":"""
   SELECT 
   place,
   COUNT(*) AS deep_earthquake_count
   FROM earthquakes
   WHERE depth_km > 300
   GROUP BY place
   ORDER BY deep_earthquake_count DESC
   LIMIT 10;

   """
}
   

print("Already has data")

# ************************************
# Streamlit Displaying Data in UI
# ************************************

st.title("DashBoard for EarthQuake Data Analysis using USGI API")
st.write("Select your question from DropDown")

# ************************************
# Drop Down Box
# ************************************

query_from_user = st.selectbox("Choose the Question",list(Queries.keys()))

# ************************************
# Query Click Button
# ************************************

if st.button("Click Here"):
    query = Queries[query_from_user]
    df = pd.read_sql(query,Engine)
    st.dataframe(df,use_container_width=True)