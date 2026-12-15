import great_expectations as gx
from typing import Tuple, List

from great_expectations.core.batch_definition import BatchDefinition
from great_expectations.data_context import AbstractDataContext
from great_expectations.datasource.fluent import DataAsset
from great_expectations.datasource.fluent.interfaces import Batch
from great_expectations.datasource.fluent.sources import DataSourceManager
from termcolor import cprint
import pandas as pd

def create_gx_components(dataframe:pd.DataFrame) -> Tuple[AbstractDataContext, DataSourceManager, DataAsset, BatchDefinition, Batch]:
    """
    Function used to create gx context, data_source, data_asset,
    batch_definition, and the batch. Components needed to make expectations with pandas dataframe.
    :param dataframe:pd.DataFrame:
    :return context:AbstractDataContext:
    """
    # Creating a context that serves as a entrypoint to use gx components.
    context = gx.get_context()

    data_source = context.data_sources.add_pandas('pandas')
    data_asset = data_source.add_dataframe_asset(name='Peloton customer data asset')

    batch_definition = data_asset.add_batch_definition_whole_dataframe('Batch Definition')
    batch = batch_definition.get_batch(batch_parameters={'dataframe': dataframe})

    return context, data_source, data_asset, batch_definition, batch

def validate_data(dataframe:pd.DataFrame):
    # Creating the necessary gx components.
    context, data_source, data_asset, batch_definition, batch = create_gx_components(dataframe)

    expectation = gx.expectations.ExpectColumnValuesToBeInSet(
        column='churned',
        value_set=['no', 'yes']
    )



dataframe = pd.read_csv('../../data/raw data/subscriptions.csv')
validate_data(dataframe)