import pandas as pd
import os

def load_data(file_path:str) -> pd.DataFrame:
    # Loads csv file and returns dataframe.
    # If no file is found, raises a error.
    if not os.path.exists(file_path):
        raise FileNotFoundError(f'No file found ({file_path}).')

    return pd.read_csv(file_path)
