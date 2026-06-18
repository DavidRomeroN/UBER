from mage_ai.data_preparation.repo_manager import get_repo_path
from mage_ai.io.bigquery import BigQuery
from mage_ai.io.config import ConfigFileLoader
from pandas import DataFrame
from os import path

if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter

GCP_PROJECT = 'theta-bliss-499713-c3'
BQ_DATASET = 'uber_data_engineering'


@data_exporter
def export_data_to_big_query(data, **kwargs) -> None:
    """
    Exporta las tablas dimensionales y de hechos generadas en el bloque
    transform hacia BigQuery.
    """
    config_path = path.join(get_repo_path(), 'io_config.yaml')
    config_profile = 'default'

    for key, value in data.items():
        table_id = f'{GCP_PROJECT}.{BQ_DATASET}.{key}'
        BigQuery.with_config(ConfigFileLoader(config_path, config_profile)).export(
            DataFrame(value),
            table_id,
            if_exists='replace',
        )
