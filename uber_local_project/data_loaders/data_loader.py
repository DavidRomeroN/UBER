import pandas as pd
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader

@data_loader
def load_data_from_file(*args, **kwargs):
    # Ruta interna donde Docker montó tu archivo csv
    path = '/home/src/uber_data_abril_50k.csv'
    return pd.read_csv(path)