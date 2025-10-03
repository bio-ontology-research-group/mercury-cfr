import pandas as pd
import pygeohydro.pynhd as pynhd
from pygeohydro import Nwis 

# Suppress warnings for cleaner output
import warnings
warnings.filterwarnings('ignore', 'GeoPandas', UserWarning)

def get_streamcat_comparison(sites_df):
    """
    Takes a DataFrame with site info and coordinates, queries for NHDPlusV2 COMIDs,
    then queries the StreamCat API for watershed areas and returns a comparison table.
    """
    
    # Create a list of coordinate tuples (longitude, latitude)
    # Note: West longitude must be negative
    coords = list(zip(sites_df['west'], sites_df['north']))

    # Use the Nwis class from pygeohydro to get the NHDPlus COMID for each coordinate
    # This queries the EPA's Point Indexing Service
    print("Fetching COMIDs for each coordinate pair...")
    comids_df = Nwis.get_basins(coords)
    sites_df = comids_df['comid'].astype(int)
    print("...COMIDs retrieved.")

    # Get the list of COMIDs to query StreamCat
    comid_list = sites_df.tolist()

    # Query the StreamCat API using pynhd
    # We request a common metric ('fert') for the watershed ('ws') area of interest
    # and also specify that we want the watershed area in sq km returned.
    print("\nQuerying StreamCat API for watershed areas...")
    streamcat_df = pynhd.streamcat(
        metric_names=['fert'],  # A placeholder metric is needed to get the area
        metric_areas=['ws'],
        comids=comid_list,
        area_sqkm=True
    )
    print("...StreamCat data retrieved.")

    # Merge the StreamCat results back with our original sites DataFrame
    # The returned area column is named 'WsAreaSqKm'
    comparison_df = pd.merge(
        sites_df,
        streamcat_df,
        left_on='NHDPlusV2 COMID',
        right_on='comid',
        how='left'
    )

    # Clean up and calculate the difference
    comparison_df = comparison_df.drop(columns=['comid', 'north', 'west'])
    comparison_df.rename(columns={'WsAreaSqKm': 'StreamCat WsArea (km²)'}, inplace=True)
    
    # Ensure numeric types for calculation
    comparison_df['Manuscript Area (km²)'] = pd.to_numeric(comparison_df['Manuscript Area (km²)'])
    comparison_df = pd.to_numeric(comparison_df)

    comparison_df = (
        (comparison_df['Manuscript Area (km²)'] - comparison_df) /
        comparison_df * 100
    ).round(1).astype(str) + '%'

    # Reorder columns to match the supplementary table
    final_cols = []
    return comparison_df[final_cols]

# --- Main execution ---
if __name__ == "__main__":
    # Input data from your manuscript's supplementary table
    # I've recreated it here for this script.
    data = {
        'Site Location (CFR km)': [0.0, 9.7, 15.8, 23, 27.5, 28.8, 31.4, 33, 35, 46.2, 52, 56.2, 67.1, 80.9, 93.8, 94, 97.7, 106.7, 108, 108.8, 112.8, 118.1, 121.8, 124, 125.7, 133.2, 147.2, 152, 153.3, 162.2, 174, 175.7, 182, 185.2, 201.1, 209.0, 210, 210.6, 214.3, 227.7, 238, 242.3, 261, 266.8, 313.6, 317.8, 336.1, 425.9],
        'Tributary Name': [''] * 48,
        'Manuscript Area (km²)': [0.0] * 48,
        'north': [45.9957, 46.0039, 46.0129, 46.0195, 46.0437, 46.064, 46.0956, 46.0993, 46.1214, 46.1924, 46.2259, 46.2653, 46.3177, 46.3985, 46.4731, 46.4727, 46.4975, 46.5131, 46.5208, 46.5194, 46.5367, 46.5557, 46.5807, 46.5829, 46.5899, 46.596, 46.6409, 46.6291, 46.6622, 46.6956, 46.7125, 46.7036, 46.6985, 46.7003, 46.7148, 46.7254, 46.717, 46.7263, 46.7515, 46.825, 46.8898, 46.8795, 46.7765, 46.9067, 47.0151, 47.0069, 47.0146, 47.342],
        'west': [-112.5392, -112.6441, -112.7258, -112.79, -112.7972, -112.8012, -112.8051, -112.8173, -112.8314, -112.7692, -112.7657, -112.7445, -112.7359, -112.7422, -112.7283, -112.7287, -112.7425, -112.7944, -112.7969, -112.8074, -112.8251, -112.871, -112.8994, -112.9087, -112.9297, -113.0088, -113.1196, -113.1494, -113.1496, -113.229, -113.3296, -113.3466, -113.3783, -113.4315, -113.583, -113.676, -113.6766, -113.6939, -113.7199, -113.8126, -113.8281, -113.933, -114.0704, -114.1574, -114.5086, -114.5486, -114.7397, -114.7841]
    }
    
    # Create a pandas DataFrame
    sites_df = pd.DataFrame(data)

    # Run the comparison function
    final_table = get_streamcat_comparison(sites_df)

    # Display the final table
    print("\n--- Comparison Table ---")
    print(final_table.to_string())

