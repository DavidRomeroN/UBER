import pandas as pd

@data_loader
def load_data_from_file(*args, **kwargs):
    # Ruta donde Docker montó tu carpeta local
    path = '/home/src/uber_data.csv'
    return pd.read_csv(path)