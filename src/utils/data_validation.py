import great_expectations as gx
from typing import Tuple, List, Any
import sys

from great_expectations.core.batch_definition import BatchDefinition
from great_expectations.data_context import AbstractDataContext
from great_expectations.datasource.fluent import DataAsset
from great_expectations.datasource.fluent.interfaces import Batch
from great_expectations.datasource.fluent.sources import DataSourceManager
#from termcolor import cprint
import pandas as pd

def create_gx_components(dataframe:pd.DataFrame) -> Batch
    """
    Function used to create gx context, data_source, data_asset,
    batch_definition, and the batch. Components needed to make expectations with pandas dataframe.
    :param dataframe:pd.DataFrame:
    :return context:AbstractDataContext:
    """

    # Creating a context that serves as a entrypoint to use gx components.
    context = gx.get_context()

    data_source = context.data_sources.add_pandas('pandas')
    data_asset = data_source.add_dataframe_asset(name='data asset')

    batch_definition = data_asset.add_batch_definition_whole_dataframe('batch Definition')
    batch = batch_definition.get_batch(batch_parameters={'dataframe': dataframe})

    return batch

def validate_columns(column:str, batch:Batch) -> dict[str, str | bool| dict]:
    """
    Validation for if column passed in exist within the dataframe.
    :param column:str
    :param batch:Batch
    :return dict[str, str | bool| dict]
    """

    expectation = gx.expectations.ExpectColumnToExist(column=column)
    return batch.validate(expectation)

def validate_values(column:str, values:tuple, batch:Batch) -> dict[str, str | bool| dict]:
    """
    Validation for if the column only contains the values that is passed in.
    :param column:str
    :param values:tuple[]
    :param batch:Batch
    :return:
    """
    expectation = gx.expectations.ExpectColumnValuesToBeInSet(column=column, value_set=values)
    return batch.validate(expectation)

def validate_numeric_range(column:str, min_value:int, max_value:int, batch:Batch) -> dict[str, str | bool| dict]:
    """
    Validation for if the values in the column falls under the given numeric range.
    :param column:
    :param min_value:
    :param max_value:
    :param batch:
    :return:
    """
    expectation = gx.expectations.ExpectColumnValuesToBeBetween(column=column, min_value=min_value, max_value=max_value)
    return batch.validate(expectation)

def validate_missing_values(column:str, batch:Batch) -> dict[str, str | bool| dict]:
    """
    To validate if critical columns contain any missing values.
    :param column:
    :param batch:
    :return:
    """
    expectation = gx.expectations.ExpectColumnValuesToNotBeNull(column=column)
    return batch.validate(expectation)

def validate_dataframe(dataframe:pd.DataFrame):
    # Creating the necessary gx components.
    results = tuple()
    failed_expectations = []
    batch = create_gx_components(dataframe)

    for col in ('customer_id', 'signup_date', 'plan_type', 'plan_tier', 'monthly_price', 'acquisition_channel', 'primary_device', 'age_group', 'churned',
              'churn_date', 'cancel_reason', 'workouts_completed', 'minutes_active', 'classes_booked', 'support_tickets'):
        column_result = validate_columns(col, batch)

        if not column_result['success']:
            # Checks if expectations failed or not, then adds to failed_expectations list
            failed_expectations.append(column_result['expectation_config']['type'])

        # Appends the expectation into results regardless if it failed or not.
        results += (column_result, )

        # Validating the different values, numerical ranges and any missing values for each column.
        match col:
            case 'customer_id':
                # Validating both numerical range and missing values for customer_id.
                result = validate_numeric_range(col, 1, 4200, batch)
                missing_value_result = validate_missing_values(col, batch)

                results += (result, missing_value_result, )
                continue

            case 'plan_type':
                result = validate_values(col, ('monthly', 'annual'), batch)

            case 'plan_tier':
                result = validate_values(col, ('basic', 'plus', 'premium'), batch)

            case 'monthly_price':
                result = validate_numeric_range(col, 1, 30, batch)

            case 'acquisition_channel':
                result = validate_values(col, ('promo_offer', 'referral', 'paid_social', 'partner', 'organic'), batch)

            case 'primary_device':
                result = validate_values(col, ('ios', 'android', 'web'), batch)

            case 'age_group':
                result = validate_values(col, ('18-24', '25-34', '35-44', '45-54', '55+'), batch)

            case 'churned':
                # Validating both numerical range and missing values for target variable.
                result = validate_values(col, ('yes', 'no'), batch)
                missing_value_result = validate_missing_values(col, batch)

                results += (result, missing_value_result, )
                continue

            case 'cancel_reason':
                result = validate_values(col, ('found_alternative', 'not_using_enough', 'too_expensive', 'technical_issues', 'other', None), batch)

            case 'workouts_completed':
                result = validate_numeric_range(col, 0, 450, batch)

            case 'minutes_active':
                result = validate_numeric_range(col, 0, 15000, batch)

            case 'classes_booked':
                result = validate_numeric_range(col, 0, 30, batch)

            case 'support_tickets':
                result = validate_numeric_range(col, 0, 25, batch)

            case _:
                continue

        # Appends the result from the match statement above.
        results += (result, )

    # Comparing successful expectations to failed expectations
    total_checks = len(results)
    successful_checks = sum(1 for result in results if result['success']) # List comprehension to count number of successful checks.
    failed_checks = len(failed_expectations)

    if successful_checks >= failed_checks:
        print(f'Data Validation Passed: {successful_checks} / {total_checks} validation checks were successful.')
    else:
        print(f'Data Validation Failed: {failed_checks} / {total_checks} validation checks failed.')
        print(f'Failed Expectations: {failed_expectations}.')

    return results['success'], failed_expectations
