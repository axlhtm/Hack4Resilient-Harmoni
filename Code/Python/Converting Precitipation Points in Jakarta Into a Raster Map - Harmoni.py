# =============================================================================
# CONVERTING PRECITIPATION  POINTS IN JAKARTA INTO A RASTER MAP
# =============================================================================

# IMPORT PYTHON LIBRARIES
import geopandas as gpd
import numpy as np
import os
import pandas as pd
import rasterio
from pyproj import Transformer
from rasterio.transform import from_origin
from rasterio.warp import calculate_default_transform, reproject, Resampling
from shapely.geometry import Point

# I. LOAD FLOOD INCIDENTS DATA 
def flood_incidents():
    '''
    Import an Excel file containing flood incidents and save it as a list
    '''
    # Define file path
    flood_incidents_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Excel\Tanggal Genangan Banjir Jakarta 2020 - BPBD.xlsx"
    # Read all sheets if multiple exist, or just the first sheet
    flood_incidents = pd.read_excel(flood_incidents_path, sheet_name=0)
    # Return the function
    return flood_incidents
flood_incidents = flood_incidents()

# II. LOAD SENSORS AND GEOJSON DATA
def load_arr_data_for_date(target_date):
    '''
    Import historical rain and Automatic Rain Recorder (ARR) geo data 
    and merge into a DataFrame for a specific date
    '''
    # Paths
    arr_geojson_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Sensor Station\Automatic Rain Recorder (ARR) - Jakarta.geojson"
    arr_data_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Excel\Curah Hujan Harian Maksimum - Pos Hujan.xlsx"
    # Load rainfall data (all sheets into dict)
    rainfall_dict = pd.read_excel(arr_data_path, sheet_name=None)
    # Load ARR geojson data
    arr_meta = gpd.read_file(arr_geojson_path)
    # Define an empty variable to store data
    result_list = []
    # Set a foor loop
    for sensor_name, df_rainfall in rainfall_dict.items():
        # Rename columns consistently
        df_rainfall = df_rainfall.rename(columns={df_rainfall.columns[0]: "date",
                                                 df_rainfall.columns[1]: "Rate Rainfall"})
        df_rainfall["date"] = pd.to_datetime(df_rainfall["date"])
        # Filter only target date
        row = df_rainfall[df_rainfall["date"] == pd.to_datetime(target_date)]
        if not row.empty:
            row = row.assign(**{"Sensor ID": sensor_name})
            result_list.append(row)
    # Combine into single DataFrame
    rainfall_on_date = pd.concat(result_list, ignore_index=True)
    # Merge with metadata
    final_df = rainfall_on_date.merge(arr_meta.drop(columns="geometry"),
                                      left_on="Sensor ID",
                                      right_on="Nama_Pos",   # <- adjust if column name differs
                                      how="left")
    # Select relevant columns
    final_df = final_df[["Sensor ID", "Latitude", "Longitude",
                         "Provinsi", "Kecamatan", "Kelurahan",
                         "Rate Rainfall"]]
    # Return the function
    return final_df

# III. CURATED PRECITIPATION RATE BY FLOOD DATE
def arr_by_date():
    '''
    This function curates rain dataframes by flood date
    '''
    # Define a dictionary
    arr_by_date = {}
    # Loop the flood date
    for date in flood_incidents["Date"]:
        try:
            df = load_arr_data_for_date(date)
            arr_by_date[date] = df
            print(f"Processed: {date}, records: {len(df)}")
        except Exception as e:
            print(f"Error processing {date}: {e}")
    # Return the function
    return arr_by_date
curated_arr = arr_by_date()

# IV. INTERPOLATE PRECITIPATION RATE 
def idw_interpolation(x, y, z, xi, yi, power=2):
    """
    IDW interpolation in projected coordinates
    """
    dist = np.sqrt((xi[..., None] - x)**2 + (yi[..., None] - y)**2)
    dist[dist == 0] = 1e-10  # avoid division by zero
    weights = 1 / dist**power
    weights /= weights.sum(axis=-1, keepdims=True)
    zi = np.sum(weights * z, axis=-1)
    return zi

# V. RASTERIZE PRECITIPATION RATE
def make_idw_rasters(curated_arr, power=2, res=100):
    """
    Create IDW rasters at ~100m resolution.
    Interpolates in EPSG:3857 (meters), reprojects to EPSG:4326,
    and clips to Jakarta boundary.
    """
    import rasterio.mask

    # Define output path
    out_dir = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Raster\Precitipation B"
    os.makedirs(out_dir, exist_ok=True)

    # Load Jakarta boundary (EPSG:4326)
    boundary_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Jakarta Boundary.geojson"
    jakarta = gpd.read_file(boundary_path).to_crs("EPSG:4326")

    # Transformer: WGS84 (EPSG:4326) -> Web Mercator (EPSG:3857)
    transformer = Transformer.from_crs("EPSG:4326", "EPSG:3857", always_xy=True)

    for date, df in curated_arr.items():
        if df.empty:
            print(f"⚠️ Skipped {date}: no rainfall data")
            continue

        # Convert station points to EPSG:3857
        lons = df["Longitude"].values
        lats = df["Latitude"].values
        xs, ys = transformer.transform(lons, lats)
        vals = df["Rate Rainfall"].values

        # Use Jakarta boundary extent in EPSG:3857
        jakarta_3857 = jakarta.to_crs("EPSG:3857")
        x_min, y_min, x_max, y_max = jakarta_3857.total_bounds

        # Define grid
        grid_x, grid_y = np.meshgrid(
            np.arange(x_min, x_max, res),
            np.arange(y_min, y_max, res)
        )

        # Interpolate with IDW
        grid_vals = idw_interpolation(xs, ys, vals, grid_x, grid_y, power=power)

        # Raster transform in EPSG:3857
        transform = from_origin(x_min, y_max, res, res)

        # Temporary file in EPSG:3857
        tmp_path = os.path.join(out_dir, f"_temp_{date}.tif")
        with rasterio.open(
            tmp_path,
            "w",
            driver="GTiff",
            height=grid_vals.shape[0],
            width=grid_vals.shape[1],
            count=1,
            dtype=str(grid_vals.dtype),
            crs="EPSG:3857",
            transform=transform,
        ) as dst:
            dst.write(grid_vals, 1)

        # Reproject to EPSG:4326
        out_path = os.path.join(out_dir, f"rainfall_idw_100m_{date}.tif")
        with rasterio.open(tmp_path) as src:
            transform, width, height = calculate_default_transform(
                src.crs, "EPSG:4326", src.width, src.height, *src.bounds
            )
            kwargs = src.meta.copy()
            kwargs.update({
                "crs": "EPSG:4326",
                "transform": transform,
                "width": width,
                "height": height
            })
            with rasterio.open(out_path, "w", **kwargs) as dst:
                for i in range(1, src.count + 1):
                    reproject(
                        source=rasterio.band(src, i),
                        destination=rasterio.band(dst, i),
                        src_transform=src.transform,
                        src_crs=src.crs,
                        dst_transform=transform,
                        dst_crs="EPSG:4326",
                        resampling=Resampling.nearest
                    )

        # Clip to Jakarta boundary in EPSG:4326
        geom = [jakarta.unary_union.__geo_interface__]
        with rasterio.open(out_path) as src:
            out_image, out_transform = rasterio.mask.mask(src, geom, crop=True)
            out_meta = src.meta.copy()
            out_meta.update({
                "height": out_image.shape[1],
                "width": out_image.shape[2],
                "transform": out_transform
            })

        clipped_path = os.path.join(out_dir, f"rainfall_idw_100m_{date}_clipped.tif")
        with rasterio.open(clipped_path, "w", **out_meta) as dest:
            dest.write(out_image)

        os.remove(tmp_path)  # cleanup
        print(f"✅ Raster saved (clipped to Jakarta) in EPSG:4326: {clipped_path}")
#make_idw_rasters(curated_arr, power=2, res=100)

# VI. EXPORT GEOJSON FILE 
def save_rain_as_geojson(flood_incidents, rain_dict, save_dir):
    """
    Loop through flood_incidents, convert rain data to GeoDataFrame, 
    and save as GeoJSON per date.
    
    Parameters:
        flood_incidents (pd.DataFrame): DataFrame with column "Date"
        rain_dict (dict): Dictionary with key=date (string or datetime), value=rain dataframe
        save_dir (str): Directory to save GeoJSON files
    """
    # Change directory
    os.makedirs(save_dir, exist_ok=True)  # make sure directory exists
    # Set a for loop
    for date in flood_incidents["Date"]:
        # get rain dataframe for the date
        if date not in rain_dict:
            print(f"⚠️ No rain data for {date}, skipping...")
            continue
        df = rain_dict[date]
        # make GeoDataFrame
        gdf = gpd.GeoDataFrame(
            df,
            geometry=gpd.points_from_xy(df["Longitude"], df["Latitude"]),
            crs="EPSG:4326"  # WGS84
        )
        # file name
        out_path = os.path.join(save_dir, f"{date}.geojson")
        # save as GeoJSON
        gdf.to_file(out_path, driver="GeoJSON")
        print(f"✅ Saved {out_path}")
save_dir = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\GeoJSON\Precitipation"
save_rain_as_geojson(flood_incidents, curated_arr, save_dir)