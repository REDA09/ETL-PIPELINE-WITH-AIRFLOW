# scripts/load.py
import os
import boto3
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from io import BytesIO

load_dotenv()

# MinIO
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ROOT_USER")
MINIO_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD")
MINIO_BUCKET_TRANSFORMED = os.getenv("MINIO_BUCKET_TRANSFORMED", "transformed-weather")

# Postgres
POSTGRES_USER = os.getenv("POSTGRES_USER", "weather_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "weather_pass")
POSTGRES_DB = os.getenv("POSTGRES_DB", "weather_db")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", 5432)

def load_to_postgres():
    # Connexion MinIO
    s3_client = boto3.client(
        's3',
        endpoint_url=f"http://{MINIO_ENDPOINT}",
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY
    )

    # Télécharger CSV transformé
    obj = s3_client.get_object(Bucket=MINIO_BUCKET_TRANSFORMED, Key="weather_maroc_transformed.csv")
    df = pd.read_csv(obj['Body'])

    # Connexion Postgres
    engine = create_engine(f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}")
    
    # Charger dans la table weather_data
    df.to_sql('weather_data', engine, if_exists='append', index=False)
    print(f"{len(df)} lignes insérées dans weather_data")

if __name__ == "__main__":
    load_to_postgres()
