# =============================================================================
# CHECKING AVERAGE PRECITIPATION VALUE FROM RASTER FILES
# =============================================================================

# IMPORT PYTHON LIBRARIES
import os 
import numpy as np 
import pandas as pd 
import rasterio

# DEFINE PRECITIPATION RASTER FOLDER 
folder_path = r"G:\My Drive\Work Data\Harmoni\Hackaton\Hack4Resilient\Curated Dataset\Raster\Precipitation"

# CHECK AVERAGE, MINIMUM, MAXIMUM PRECIPITATION VALUE 
def precitipation_data(): 
    '''
    This function checks the average, minimum, and maximum precipitation 
    values from raster files and saves them as a dataframe
    '''
    # List to store results
    results = []
    # Loop through all files in the folder
    for file in os.listdir(folder_path):
        if file.endswith(".tif"):  # Only process GeoTIFF files
            raster_path = os.path.join(folder_path, file)
            
            with rasterio.open(raster_path) as src:
                band1 = src.read(1)  # read first band
                band1 = np.where(band1 == src.nodata, np.nan, band1)  # mask nodata
                
                avg_precip = np.nanmean(band1)   # compute average
                min_precip = np.nanmin(band1)   # compute minimum
                max_precip = np.nanmax(band1)   # compute maximum
                
                results.append({
                    "Date": file,
                    "Average": avg_precip,
                    "Minimum": min_precip,
                    "Maximum": max_precip
                })
    # Convert results to a DataFrame
    df = pd.DataFrame(results)
    # Return the Function
    return df
precitipation_data = precitipation_data()

