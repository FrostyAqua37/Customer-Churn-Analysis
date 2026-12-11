import pandas as pd
from rich import print

def combine_dataframes(**kwargs) -> pd.DataFrame:
    # Takes in 2 or more dataframes packed in a dictionary and combined.
    # Calculates the sum of gym activity for each customer to make it compatible with the other dataframe.
    usage_grouped = kwargs['usage'].groupby('customer_id')[['workouts_completed', 'minutes_active', 'classes_booked', 'support_tickets']].sum().reset_index()
    usage_grouped = usage_grouped.drop('customer_id', axis=1)

    # Combines dataframes and returns it.
    return kwargs['subscriptions'].join(usage_grouped)

def replace_null(dataframe:pd.DataFrame) -> pd.DataFrame:
    # Replacing missing values in cancel_reason with 'not_specified' for customers who canceled without giving a reason.
    missing_values = (dataframe['churned'] == 'yes') & (dataframe['cancel_reason'].isnull())
    dataframe[missing_values, 'cancel_reason'] = dataframe.loc[missing_values, 'cancel_reason'].fillna("not_specified")

    return dataframe

def preprocess_data(dataframe:pd.DataFrame, target:str = 'churned') -> pd.DataFrame:
    """
    Cleaning dataframe for further processing.
    Actions performed on dataframe;
        - Trimming whitespace from column names.
        - Converting mismatched column values i.e. from capitalized values to lowercase value.
        - Replacing churn values (yes/no) to 0s and 1s.
        - Dropping unnecessary columns like customer_id.
        - Converting minutes_active from float to integer datatype.
    """

    dataframe.columns = dataframe.columns.str.strip()   # Removing whitespace.
    dataframe['plan_tier'] = dataframe['plan_tier'].str.lower()

    if target in dataframe.columns and dataframe[target].dtype == 'object':
        # Replacing churn values with 0s and 1s, and removing whitespace.
        dataframe[target] = dataframe[target].str.strip().map({'no': 0, 'yes': 1})

    for col in ('customer_id', 'customer_ID', 'customerID'):
        # Dropping unnecessary columns.
        if col in dataframe.columns:
            dataframe = dataframe.drop(col, axis=1)

    if 'minutes_active' in dataframe.columns and dataframe['minutes_active'].dtype == 'float64':
        # Converting column from float64 to int64
        dataframe['minutes_active'] = dataframe['minutes_active'].astype('int64')

    return dataframe

usage = pd.read_csv('../../data/raw data/usage.csv')
subscriptions = pd.read_csv('../../data/raw data/subscriptions.csv')

