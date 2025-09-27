# scripts/transform.py
import os
import boto3
import pandas as pd
from io import BytesIO
from dotenv import load_dotenv

load_dotenv()

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ROOT_USER")
MINIO_SECRET_KEY = os.getenv("MINIO_ROOT_PASSWORD")
MINIO_BUCKET_RAW = os.getenv("MINIO_BUCKET_RAW", "raw-weather")
MINIO_BUCKET_TRANSFORMED = os.getenv("MINIO_BUCKET_TRANSFORMED", "transformed-weather")

def transform_minio_csv():
    # Connexion MinIO
    s3_client = boto3.client(
        's3',
        endpoint_url=f"http://{MINIO_ENDPOINT}",
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY
    )

    # Télécharger le CSV brut depuis MinIO
    obj = s3_client.get_object(Bucket=MINIO_BUCKET_RAW, Key="weather_maroc_raw.csv")
    df = pd.read_csv(obj['Body'])
    
    # Nettoyage
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df = df.dropna(subset=['city', 'date'])  # supprimer lignes sans ville ou date
    
    # Optionnel : calcul température moyenne
    df['t_mean'] = (df['t_max'] + df['t_min']) / 2

    # Sauvegarder CSV transformé dans MinIO
    buffer = BytesIO()
    df.to_csv(buffer, index=False)
    buffer.seek(0)

    # Créer bucket si nécessaire
    try:
        s3_client.create_bucket(Bucket=MINIO_BUCKET_TRANSFORMED)
    except s3_client.exceptions.BucketAlreadyOwnedByYou:
        pass

    s3_client.upload_fileobj(buffer, MINIO_BUCKET_TRANSFORMED, "weather_maroc_transformed.csv")
    print(f"CSV transformé uploadé dans MinIO bucket: {MINIO_BUCKET_TRANSFORMED}")

if __name__ == "__main__":
    transform_minio_csv()
