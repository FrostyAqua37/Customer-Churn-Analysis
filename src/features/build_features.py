import pandas as pd

def _map_binary_series(series:pd.Series) -> pd.Series:
    """
    Apply hardcoded binary encoding to categorical features with only 2 unique values.

    This functions implements a binary encoding process on categorical features with binary values, and
    converts values in said categorical features into 0s and 1s. The mapping and certain aspects of the function is
    deterministic (hardcoded) due to the binary values being not limited to True/False values, and
    important for it to stay the same between training and serving.
    :param series:pd.Series
    :return: pd.Series
    """

    # Removes NaN and retrieves all the unique values from the series
    values = list(pd.Series(series.dropna().unique().astype('str')))
    value_set = set(values)

    if sorted(value_set) == ('no', 'yes'):
        # Replace all values in the series with 0s for annual and 1s for monthly.
        return series.map({'annual': 0, 'monthly': 1}).astype('Int64')

    # return unchanged series column have >2 unique values.
    return series

def build_features(dataframe:pd.DataFrame, target:str='churned') -> pd.DataFrame:
    """
    Applying binary encoding/one-hot encoding to categorical features to convert into numerical columns.
    This is the core function to transform raw data into Machine-Learning ready dataframe for model prediction.

    :param dataframe:pd.DataFrame
    :param target:str
    :return: pd.DataFrame
    """

    dataframe = dataframe.copy()

    # Separating categorical columns and numerical columns.
    categorical_columns = [col for col in dataframe.select_dtype(include=['object']).columns if col != target]  # Looping over columns, and checking if the dtype is of type object and excluding the target variable.

    # Separating the binary columns and multicategory columns.
    binary_columns = [col for col in categorical_columns if dataframe[col].nunique() == 2] # Checking if column have binary values.
    multi_columns = [col for col in categorical_columns if dataframe[col].nunique() > 2]   # Checking if column have >2 values.

    print(f'Binary column(s)]: {len(binary_columns)} | Multicategory column(s): {len(multi_columns)}')

    if binary_columns:
        print(f'Binary column(s): {binary_columns}')

    if multi_columns:
        print(f'Multicategory column(s): {multi_columns}')

    for col in binary_columns:
        # Converting binary values to 0s and 1s.
        dataframe[col] = _map_binary_series(dataframe[col]).astype(int)

    if multi_columns:
        original_shape = dataframe.shape

        # Applying one-hot encoding on multifeature columns.
        dataframe = pd.get_dummies(dataframe, columns=multi_columns, drop_first=True)
        new_features = dataframe.shape[1] - original_shape[1] + len(multi_columns)  # Calculating number of new features
        print(f'Created {new_features} new features, from {len(multi_columns)} categorical columns')

    print(f'Feature Engineering Completed: {dataframe.shape[1]} new features.')
    return dataframe