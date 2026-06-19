from mage_ai.data_preparation.repo_manager import get_repo_path
from mage_ai.io.postgres import PostgreSQL
from mage_ai.io.config import ConfigFileLoader
from pandas import DataFrame
from os import path

if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter


@data_exporter
def export_data_to_postgres(data, **kwargs) -> None:
    """
    Exporta las 8 tablas generadas en el Transformer directamente
    a la base de datos local de PostgreSQL mapeada en docker-compose.
    """
    config_path = path.join(get_repo_path(), 'io_config.yaml')
    config_profile = 'default'

    # Abrimos la conexión con el perfil 'default' que configuramos en io_config.yaml
    with PostgreSQL.with_config(ConfigFileLoader(config_path, config_profile)) as loader:
        
        # Iteramos sobre cada tabla dentro del diccionario enviado por el Transformer
        for table_name, table_value in data.items():
            print(f"Enviando la tabla '{table_name}' hacia PostgreSQL local...")
            
            loader.export(
                DataFrame(table_value),
                schema_name='public',
                table_name=table_name,
                if_exists='replace',  # Si la tabla ya existe, la sobreescribe con los nuevos datos
                index=False           # Evita crear una columna extra con el índice de Pandas
            )