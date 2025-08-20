# =============================================================================
# PRE-PROCESSING ANNUAL FLOOD DATA IN JAKARTA 
# =============================================================================

# IMPORT PYTHON LIBRARIES
import os
import pandas as pd
import time
from geopy.exc import GeocoderTimedOut
from geopy.geocoders import Nominatim

# I. LOAD FLOOD DATA
flood_depth_2020 = pd.read_excel(r'G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Excel\Tinggi Genangan Banjir Jakarta 2020 - BPBD.xlsx')

# II. CURATE FLOOD DATA
# Define geolocator BEFORE the function
geolocator = Nominatim(user_agent="jakarta_flood_data")

# Safe reverse function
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
flood_depth_2020 = curated_flood_data(flood_depth_2020)

# III. IDENTIFY UNIQUE FLOOD INCIDENTS 
def flood_incidents(df):
    '''
    Identify unique flood dates and create a dictionary of DataFrames
    for each flood incident date.
    '''
    # Ensure Date column is in datetime format
    df["Date"] = pd.to_datetime(df["Date"])

    # Define flood date incidents (unique + sorted)
    flood_date = (
        pd.DataFrame(df["Date"].dt.strftime("%Y-%m-%d").unique(), columns=["Date"])
        .sort_values("Date")
        .reset_index(drop=True)
    )
    # Define flood dictionary with clean string keys and Date column as string
    flood_dict = {}
    for d in df["Date"].unique():
        d_str = d.strftime("%Y-%m-%d")
        subset = df[df["Date"] == d].copy()
        subset["Date"] = subset["Date"].dt.strftime("%Y-%m-%d")  # convert inside DataFrame
        flood_dict[d_str] = subset
    # Return the function
    return flood_date, flood_dict
flood_date_2020, flood_incidents_2020 = flood_incidents(flood_depth_2020)

# VI. CURATE FLOOD EVENTS 
flood_incidents_2020 = {
    date: df for date, df in flood_incidents_2020.items() if len(df) >= 15
}
flood_date_2020 = list(flood_incidents_2020.keys())
flood_date_2020 = pd.DataFrame(flood_date_2020, columns=["Date"])

# III. EXPORT AS AN EXCEL FILE 
def save_output():
    '''
    Export curated dataset as Excel files:
    - Unique flood dates
    - Flood incidents per date (multi-sheet)
    '''
    # Define location path
    save_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset"
    os.makedirs(save_path, exist_ok=True)
    # 1) Export flood incidents date
    flood_date_2020.to_excel(
        os.path.join(save_path, "Tanggal Genangan Banjir Jakarta 2020 - BPBD.xlsx"),
        index=False)
    # 2) Export flood incidents
    dict_path = os.path.join(save_path, "Kejadian Banjir Jakarta 2020 - BPBD.xlsx")
    with pd.ExcelWriter(dict_path) as writer:
        for date, subset_df in flood_incidents_2020.items():
            sheet_name = str(date)[:31]
            subset_df.to_excel(writer, sheet_name=sheet_name, index=False)
save_output()