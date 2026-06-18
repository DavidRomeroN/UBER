import pandas as pd
from google.cloud import storage
from google.oauth2 import service_account

if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test

KEY_PATH = '/home/romeronina159/uber-pipeline/pipeline/credentials.json'
BUCKET_NAME = 'uber-raw-romeronina159'
BLOB_NAME = 'uber_data.csv'
GCP_PROJECT = 'theta-bliss-499713-c3'


@data_loader
def load_data_from_api(*args, **kwargs):
    """
    Extrae el archivo CSV de viajes desde Cloud Storage usando credenciales
    de la service account configurada en la VM.
    """
    creds = service_account.Credentials.from_service_account_file(KEY_PATH)
    client = storage.Client(credentials=creds, project=GCP_PROJECT)
    bucket = client.bucket(BUCKET_NAME)
    blob = bucket.blob(BLOB_NAME)
    csv_bytes = blob.download_as_bytes()
    return pd.read_csv(pd.io.common.BytesIO(csv_bytes))


@test
def test_output(output, *args) -> None:
    assert output is not None, 'The output is undefined'
    assert 'tpep_pickup_datetime' in output.columns, 'Missing expected columns'
