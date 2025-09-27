# scripts/load.py
import os
import boto3
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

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
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "postgres")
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
    engine = create_engine(
        f"postgresql+psycopg2://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )

    # Récupérer les clés existantes pour éviter doublons (city + date)
    existing = pd.read_sql("SELECT city, date FROM weather_data", engine)
    df['date'] = pd.to_datetime(df['date']).dt.date
    existing['date'] = pd.to_datetime(existing['date']).dt.date

    df_to_insert = df.merge(existing, on=['city', 'date'], how='left', indicator=True)
    df_to_insert = df_to_insert[df_to_insert['_merge'] == 'left_only'].drop(columns=['_merge'])

    if not df_to_insert.empty:
        df_to_insert.to_sql('weather_data', engine, if_exists='append', index=False)
        print(f"{len(df_to_insert)} nouvelles lignes insérées dans weather_data")
    else:
        print("Aucune nouvelle ligne à insérer. La table est déjà à jour.")

if __name__ == "__main__":
    load_to_postgres()
