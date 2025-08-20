# =============================================================================
# PRE-PROCESSING SENSORS DATA IN JAKARTA
# =============================================================================

import geopandas as gpd
import pandas as pd

# I. LOAD SENSORS DATA
arr_geojson_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Automatic Rain Recorder (ARR) - Jakarta.geojson"
arr_data_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Excel\Curah Hujan Harian Maksimum - Pos Hujan.xlsx"

awlr_geojson_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\FEWS Platform\GeoJSON\Automatic Water Level Recorder (AWLR) - Jakarta .geojson"
awlr_data_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Excel\Tinggi Muka Air Maksimum - Pos Muka Air.xlsx"

# II. LOAD GEOJSON DATA
arr = gpd.read_file(arr_geojson_path)
awlr = gpd.read_file(awlr_geojson_path)
    
# III. CURATE PRECITIPATION DATA
def precitipation_rate(station): 
    '''
    This function merge daily precitipation data from each sensor and merge it into a GeoJSON format.
    '''
    # Load Excel sheet 
    df = pd.read_excel(arr_data_path, sheet_name=station)
    # Make sure date is in YYYY-MM-DD format
    df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
    # Create dictionary {date: rain_rate}
    precip_dict = dict(zip(df['Date'], df['Rain Rate']))
    # Add Precipitation Rate column
    arr.loc[arr['Nama_Pos'] == station, 'Precipitation Rate'] = [precip_dict]
    # Remove row at positional index 3
    df = df.drop(df.index[3])
    # Return the function
    return arr
arr = precitipation_rate('Cawang')
arr = precitipation_rate('PA Manggarai')
arr = precitipation_rate('Puskesmas Kemang')


# IV. CURATE WATER LEVEL DATA
def water_level_rate(station):
    '''
    This function merge daily water level data from each sensor and merge it into a GeoJSON format.
    '''
    # Load Excel sheet 
    df = pd.read_excel(awlr_data_path, sheet_name=station)
    # Make sure date is in YYYY-MM-DD format
    df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
    # Create dictionary {date: water_level_rate}
    water_level_dict = dict(zip(df['Date'], df['Water Level Rate']))
    # Add Water Level Rate column
    awlr.loc[awlr['Nama_Pos'] == station, 'Water Level Rate'] = [water_level_dict]
    # Return the function
    return awlr
awlr = water_level_rate('Krukut-Margasatwa')
awlr = water_level_rate('Halim')
awlr = water_level_rate('Buaran-Pondok_Kelapa')
awlr = water_level_rate('Tanah Kusir')
awlr = water_level_rate('Ciliwung-Mt_Haryono')
awlr = water_level_rate('PA 1 Malaka Sari')
awlr = water_level_rate('Krukut-Bendungan_Hilir')
awlr = water_level_rate('Karet Bivak')
awlr = water_level_rate('PA. Manggarai')
awlr = water_level_rate('Pasanggrahan-Kebon_Jeruk')
awlr = water_level_rate('Karet')
awlr = water_level_rate('PA 2 Ujung Menteng')
awlr = water_level_rate('Angke-Rawabuaya')
awlr = water_level_rate('PA 3 Marunda')

# V. EXPORT GEOJSON DATA
arr_output_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\FEWS Platform\GeoJSON\Automatic Rain Recorder (ARR) with Data- Jakarta.geojson"
arr.to_file(arr_output_path, driver="GeoJSON", encoding="utf-8")
arr_output_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\FEWS Platform\GeoJSON\Automatic Water Level Recorder (AWLR) with Data- Jakarta.geojson"
awlr.to_file(arr_output_path, driver="GeoJSON", encoding="utf-8")