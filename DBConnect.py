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
   # SQL Queries Storing as a Dictionary
   # *****************************************

Queries = {

   "1. Top 10 Strongest Earthquakes" :    
   """
   SELECT id AS ID ,place AS Place,mag AS MAG,depth_km AS Deepth_KM
   FROM earthquakes
   ORDER BY mag DESC
   LIMIT 10
   """,

   "2. Top 10 Deepest Earthquakes" :
   """
   SELECT id AS ID ,place AS Place,depth_km AS Deepth_KM
   FROM earthquakes
   ORDER BY depth_km DESC
   LIMIT 10
   """,

   "3. List of Shallow Earthquakes Below 50KM and Above 7.5 Magnitude":
   """
   SELECT id,place,mag,depth_km
   FROM earthquakes
   WHERE depth_km < 50 AND mag > 7.5
   """,

   "5. Average Magnitude per Magnitude Type":
   """
   SELECT magType,AVG(mag) AS Average_Magnitude
   FROM earthquakes
   GROUP BY magType
   """,

   "6. Year with most Earthquakes" : """
   SELECT YEAR(time) AS Year,count(*) AS EarthQuake_Count
   FROM earthquakes
   GROUP BY YEAR(Time)
   ORDER BY EarthQuake_Count DESC
   LIMIT 1; """,

   
   "7. Month with Highest No., of Earthquakes" : """
   SELECT 
   MONTH(time) AS Month_No,
   MONTHNAME(time) AS Month_Name,count(*) AS EarthQuake_Count_Per_Month
   FROM earthquakes
   GROUP BY MONTH(time),MONTHNAME(time)
   ORDER BY EarthQuake_Count_Per_Month DESC
   LIMIT 1; """,
      
   "8. Day of Week with most Earthquakes" : """
   SELECT DAYNAME(time) AS Day,count(*) AS EarthQuake_Count_Per_Day
   FROM earthquakes
   GROUP BY DAYNAME(Time)
   ORDER BY EarthQuake_Count_Per_Day DESC
   LIMIT 1; """,

   "9. Count of Earthquakes per hour of the day" : """
   SELECT HOUR(time) AS HOUR_OF_THE_DAY, count(*) AS EQ_COUNT
   FROM earthquakes
   GROUP BY HOUR(time)
   ORDER BY HOUR_OF_THE_DAY;""",

   "10. Most Active reporting Network" : """
   SELECT net, COUNT(*) AS Total_Earthquakes
   FROM earthquakes
   GROUP BY net
   ORDER BY total_earthquakes DESC
   LIMIT 1;""",

   "11. Top 5 places with Highest Casualties":"""
   SELECT place,MAX(felt) AS casualties
   FROM earthquakes
   GROUP BY place
   ORDER BY casualties DESC
   LIMIT 5;   
   """,

   "13. Average economic loss by alert level" : """
   SELECT 
    alert,
    AVG(sig) AS avg_sig,
    AVG(mag) AS avg_mag,
    AVG(mmi) AS avg_mmi
    FROM earthquakes
    GROUP BY alert
    ORDER BY avg_sig DESC;
   """,

   "14.Count of reviewed vs automatic earthquakes" : """
   SELECT status ,COUNT(*) AS count_value
   FROM earthquakes
   GROUP BY status;""",

   "15.  Count by earthquake type" : """
   SELECT type, COUNT(*) AS count_value
   FROM earthquakes
   GROUP BY type""",   

   "16.  Number of earthquakes by data type" : """
   SELECT types, COUNT(*) AS count_value
   FROM earthquakes
   GROUP BY types""",

   "18.  Events with high station coverage (nst > threshold)" : """
   SELECT id,place,nst
   FROM earthquakes
   WHERE nst > 20""",#Considered 20 as threshold

   "19.  Number of tsunamis triggered per year" : """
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
   SELECT place,MONTH(time)
   FROM earthquakes
   WHERE depth_km < 70 OR depth_km > 300
   GROUP BY place, MONTH(time)
   HAVING 
   COUNT(CASE WHEN depth_km < 70 THEN 1 END) > 0
   AND COUNT(CASE WHEN depth_km > 300 THEN 1 END) > 0;""",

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
   "identify events with the lowest data reliability (highest average error margins) " : """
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
   COUNT(*) AS deep_earthquake_coun
   FROM earthquakes
   WHERE depth_km > 300
   GROUP BY place
   ORDER BY deep_earthquake_count DESC
   LIMIT 10;

   """
}
   
print("Already has data")

# ************************************
# Streamlit Page Set Up
# ************************************
st.set_page_config(
    page_title="Global Seismic Dashboard",
    page_icon="🌍",
    layout="wide"
)
# ************************************
# Streamlit Background Color
# ************************************
st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg,#ffffff,#e6f2ff,#002147);
        border-radius:15px;
        margin-bottom:5px;
        color : #002147;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ************************************
# Streamlit Displaying Data in UI
# ************************************

st.title("DashBoard for EarthQuake Data Analysis using USGI API")
st.info("This project analyzes worldwide earthquake data to identify patterns "
"in magnitude, depth, location, and frequency over time. Using Data Analysis techniques, " 
"the project uncovers trends such as high-risk regions, deep vs shallow earthquakes,"
" and seismic activity distribution across months and years.")
# ************************************
# Drop Down Box
# ************************************

query_from_user = st.selectbox("Select your question from DropDown",list(Queries.keys()))

# ************************************
# Query Click Button
# ************************************

if st.button("Run Query",type="secondary",help="Click Here to Run the Query",use_container_width=True):
   try: 
    query = Queries[query_from_user]
    df = pd.read_sql(query,Engine)
    df = df.reset_index(drop=True)
    df.insert(0, "S.No", range(1, len(df) + 1))
    st.dataframe(df,use_container_width=True,hide_index=True)

# ************************************
# Description for Each Query
# ************************************
    if query_from_user == "1. Top 10 Strongest Earthquakes":
     st.info("Highest Magnitude Earthquake is a Strongest One." 
     "Here, above are the Top 10 Strongest Earthquakes which has highest magnitude values")
   
    elif query_from_user == "2. Top 10 Deepest Earthquakes" :
      st.info("Highest Deepth in Kilometer are the Deepest Earthquakes.So,above 10 are" 
      " the Top 10 Deepest Earthquakes")
    
    elif query_from_user == "3. List of Shallow Earthquakes Below 50KM and Above 7.5 Magnitude" :
      st.info("Above are the List of Shallow Earthquakes Below 50KM and Above 7.5 Magnitude")

    elif query_from_user == "5. Average Magnitude per Magnitude Type" :
      st.info("Above are the List of Average Magnitude per Magnitude Type")
   
    elif query_from_user == "6. Year with most Earthquakes" :
      st.info("Above is the Year with most Earthquakes and its Count")
      
    elif query_from_user == "7. Month with Highest No., of Earthquakes" :
      st.info("Above is the Month with Highest No., of Earthquakes")
   
    elif query_from_user == "8. Day of Week with most Earthquakes" :
      st.info("Above is the Day of Week with most Earthquakes")
      
    elif query_from_user == "9. Count of Earthquakes per hour of the day" :
      st.info("Above is the Count of Earthquakes per hour of the day")
      
    elif query_from_user == "10. Most Active reporting Network" :
      st.info("Above is the Most Active reporting Network")

    elif query_from_user == "11. Top 5 places with Highest Casualties" :
      st.info("Above are the Top 5 places with Highest Casualties")

    elif query_from_user == "13. Average economic loss by alert level" :
      st.info("Mostly the Economic Loss is depends on its significance and it magnitude. " 
      "Above are the information per Alert Type")

    elif query_from_user == "14.Count of reviewed vs automatic earthquakes" :
      st.info("Above are the Count of Reviewed vs Automatic earthquakes")

    elif query_from_user == "15.  Count by earthquake type" :
      st.info("Above is the Count by Earthquake Type")

    elif query_from_user == "16.  Number of earthquakes by data type" :
      st.info("Above are the Number of Earthquakes by Each Data Type")

      
    elif query_from_user == "18.  Events with high station coverage (nst > threshold)" :
      st.info("Above are the Events with high station coverage (nst > threshold)")
      
    elif query_from_user == "19.  Number of tsunamis triggered per year" :
      st.info("Above are the Number of tsunamis triggered per year")

      
    elif query_from_user == "20.  Count earthquakes by alert levels" :
      st.info("Above are the Count earthquakes by alert levels")
      
    elif query_from_user == "21.top 5 countries with the highest average magnitude of earthquakes in the past 10 years " :
      st.info("Top 5 countries with the "
      "highest average magnitude of earthquakes in the past 10 years ")
      
    elif query_from_user == "22.Find countries that have experienced both shallow and deep earthquakes within the same month" :
      st.info("The List of countries that have experienced "
       "both shallow and deep earthquakes within the same month")
      
    elif query_from_user == "23.Compute the year-over-year growth rate in the total number of earthquakes globally" :
      st.info("Theyear-over-year growth rate "
     "in the total number of earthquakes globally")
      
    elif query_from_user == "27.Find the average magnitude difference between earthquakes with tsunami alerts and those without." :
      st.info("The average magnitude difference between "
     "earthquakes with tsunami alerts and those without.")
      
    elif query_from_user == "28. Using the gap and rms columns,identify events with the lowest data reliability (highest average error margins)" :
      st.info("Above are the Top 5 places with Highest Casualties")
      
    elif query_from_user == "30. Determine the regions with the highest frequency of deep-focus earthquakes (depth > 300 km) " :
      st.info("Above are the regions with the highest"
     "frequency of deep-focus earthquakes (depth > 300 km) ")
      
   except Exception as e:
     st.error("Something Went Wrong!")
     st.error(f"Details of Error",e)
     