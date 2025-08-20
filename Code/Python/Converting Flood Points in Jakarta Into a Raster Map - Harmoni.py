# =============================================================================
# CONVERTING FLOOD POINTS IN JAKARTA INTO A RASTER MAP
# =============================================================================

# IMPORT PYTHON LIBRARIES
import geopandas as gpd
import os
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import from_origin

# I. LOAD FLOOD DATA
flood_date_2020 = pd.read_excel(r'G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Excel\Tanggal Genangan Banjir Jakarta 2020 - BPBD.xlsx')
flood_incidents_2020 = pd.read_excel(r'G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Excel\Kejadian Banjir Jakarta 2020 - BPBD.xlsx', sheet_name=None)

# II. CURATE FLOOD DATA 
flood_incidents_2020 = {
    date: df for date, df in flood_incidents_2020.items() if len(df) >= 15
}

# III. TRANSFORM FLOOD DEPTH DATA AS GEO JSON FILE 
def save_flood_as_geojson(flood_date_df, flood_dict, save_dir):
    """
    Loop through flood_date_df, convert flood depth data to GeoDataFrame, 
    and save as GeoJSON per date.
    
    Parameters:
        flood_date_df (pd.DataFrame): DataFrame with column "Date"
        flood_dict (dict): Dictionary with key=date (string or datetime), value=flood dataframe
        save_dir (str): Directory to save GeoJSON files
    """
    # make sure directory exists
    os.makedirs(save_dir, exist_ok=True)  
    
    # iterate through each flood date
    for date in flood_date_df["Date"]:
        if date not in flood_dict:
            print(f"⚠️ No flood data for {date}, skipping...")
            continue
        
        df = flood_dict[date]
        
        if df.empty:
            print(f"⚠️ Flood dataframe for {date} is empty, skipping...")
            continue
        
        # make GeoDataFrame (Longitude, Latitude required)
        gdf = gpd.GeoDataFrame(
            df,
            geometry=gpd.points_from_xy(df["Longitude"], df["Latitude"]),
            crs="EPSG:4326"  # WGS84
        )
        
        # construct file name (replace ":" in datetime if exists)
        date_str = str(date).replace(":", "-")
        out_path = os.path.join(save_dir, f"{date_str}.geojson")
        
        # save as GeoJSON
        gdf.to_file(out_path, driver="GeoJSON")
        print(f"✅ Saved {out_path}")

# Example usage
save_dir = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Flood Hazzard"
save_flood_as_geojson(flood_date_2020, flood_incidents_2020, save_dir)