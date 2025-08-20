# =============================================================================
# PRE-PROCESSING CROUWDSOURCED FLOOD DEPTH REPORT 
# =============================================================================

# IMPORT PYTHON LIBARRIES
import geopandas as gpd
import os
import pandas as pd
import time
from geopy.exc import GeocoderTimedOut
from geopy.geocoders import Nominatim

# I. LOAD GEOJSON FILE 
crouwdsourced_flood_2016 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2016.geojson")
crouwdsourced_flood_2017 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2017.geojson")
crouwdsourced_flood_2018 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2018.geojson")
crouwdsourced_flood_2019 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2019.geojson")
crouwdsourced_flood_2020 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2020.geojson")
crouwdsourced_flood_2021 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2021.geojson")
crouwdsourced_flood_2022 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2022.geojson")
crouwdsourced_flood_2023 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2023.geojson")
crouwdsourced_flood_2024 = gpd.read_file(r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report\Crouwdsource Flood Depth Report - 2024.geojson")


# II. CURATE CROUWDSOURCED FLOOD DEPTH REPORT  
geolocator = Nominatim(user_agent="jakarta_flood_data")
def safe_reverse(lat, lon, retries=3, delay=2):
    for attempt in range(1, retries + 1):
        try:
            return geolocator.reverse((lat, lon), language="id", timeout=10)
        except GeocoderTimedOut:
            print(f"GeocoderTimedOut for ({lat}, {lon}) - retry {attempt}/{retries}")
            time.sleep(delay)
        except Exception as e:
            print(f"Error reverse geocoding ({lat}, {lon}): {e} - retry {attempt}/{retries}")
            time.sleep(delay)
    return None
# Main processing function
def curated_flood_data(df):
    df = df[["Lintang", "Bujur", "Tanggal_Ke", "TG_Max"]].copy()
    df = df.rename(columns={
        'Lintang': 'Latitude',
        'Bujur': 'Longitude',
        'Tanggal_Ke': 'Date',
        'TG_Max': 'Water Depth'
    })
    df['Date'] = pd.to_datetime(df['Date']).dt.date
    df["Kota"] = ""
    df["Kecamatan"] = ""
    df["Kelurahan"] = ""
    total_rows = len(df)
    for i, row in enumerate(df.itertuples(index=False), start=1):
        print(f"Processing row {i}/{total_rows}")
        location = safe_reverse(row.Latitude, row.Longitude)
        if location:
            address = location.raw.get("address", {})
            df.at[i-1, "Kota"] = address.get("city") or address.get("municipality") or address.get("county")
            df.at[i-1, "Kecamatan"] = address.get("suburb") or address.get("city_district")
            df.at[i-1, "Kelurahan"] = address.get("village") or address.get("neighbourhood")
        else:
            print(f"Failed to get address for row {i}")
        time.sleep(1)  # rate limit
    return df
#crouwdsourced_flood_2016  = curated_flood_data(crouwdsourced_flood_2016)
crouwdsourced_flood_2017  = curated_flood_data(crouwdsourced_flood_2017)
crouwdsourced_flood_2018  = curated_flood_data(crouwdsourced_flood_2018)
crouwdsourced_flood_2019  = curated_flood_data(crouwdsourced_flood_2019)
crouwdsourced_flood_2020  = curated_flood_data(crouwdsourced_flood_2020)
crouwdsourced_flood_2021  = curated_flood_data(crouwdsourced_flood_2021)
crouwdsourced_flood_2022  = curated_flood_data(crouwdsourced_flood_2022)
crouwdsourced_flood_2023  = curated_flood_data(crouwdsourced_flood_2023)
crouwdsourced_flood_2024  = curated_flood_data(crouwdsourced_flood_2024)

# III AGREGATE REPORT INCIDENTS
compiled = (
    crouwdsourced_flood_2016
    .groupby(["Date", "Kelurahan"])
    .size()  # count number of rows
    .reset_index(name="Number_of_Reports")
)

# IV. EXPORT AS GEOJSON FILES 
# Folder to save outputs
output_folder = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Crouwdsourced Flood Depth Report"

# Dictionary of your yearly DataFrames
all_dfs = {
    2016: crouwdsourced_flood_2016,
    2017: crouwdsourced_flood_2017,
    2018: crouwdsourced_flood_2018,
    2019: crouwdsourced_flood_2019,
    2020: crouwdsourced_flood_2020,
    2021: crouwdsourced_flood_2021,
    2022: crouwdsourced_flood_2022,
    2023: crouwdsourced_flood_2023,
    2024: crouwdsourced_flood_2024,
}

# Loop through and save each as GeoJSON
for year, df in all_dfs.items():
    gdf = gpd.GeoDataFrame(
        df,
        geometry=gpd.points_from_xy(df["Longitude"], df["Latitude"]),
        crs="EPSG:4326"
    )
    
    output_path = os.path.join(output_folder, f"Crowdsourced Flood Depth Report Curated - {year}.geojson")
    gdf.to_file(output_path, driver="GeoJSON")
    
    print(f"✅ Saved {year} -> {output_path}")
    
# V. LOAD TWITTER DATA
def twitter_data():
    '''
    This function load twitter data and merged it as a dataset
    '''
    # Folder path
    folder_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Excel"
    # List to store DataFrames
    dfs = []
    # Loop through files in the folder
    for file in os.listdir(folder_path):
        if file.startswith("banjir_jakarta_tweets_date_") and file.endswith(".csv"):
            file_path = os.path.join(folder_path, file)
            df = pd.read_csv(file_path, encoding="utf-8", low_memory=False)
            dfs.append(df)
    # Merge all into one DataFrame
    merged_df = pd.concat(dfs, ignore_index=True)
    # Remove duplicates
    merged_df = merged_df.drop_duplicates()
    merged_df = merged_df[merged_df["username"] != "SkaJlm3knBrutal"]
    # Return the funciton
    return merged_df
twitter_data = twitter_data()

# Define output path
output_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\JSON\Tweet Data\Tweet Scraped Data.json"

# Save DataFrame as JSON
twitter_data.to_json(output_path, orient="records", force_ascii=False, indent=2)