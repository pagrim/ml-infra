import boto3
from botocore.client import Config
import os


def create_model_storage_bucket():

    s3 = boto3.client(
        's3',
        endpoint_url='http://endpoint.rustfs.ml',
        aws_access_key_id=os.environ['RUSTFS_ACCESS_KEY'],
        aws_secret_access_key=os.environ['RUSTFS_SECRET_KEY'],
        region_name='us-east-1',
        config=Config(
            signature_version='s3v4',
            s3={'addressing_style': 'path'},
        ),
    )

    MODEL_BUCKET_NAME = 'ml-model'

    try:
        s3.create_bucket(Bucket=MODEL_BUCKET_NAME)
        print(f'Bucket {MODEL_BUCKET_NAME} created.')
    except (s3.exceptions.BucketAlreadyExists, s3.exceptions.BucketAlreadyOwnedByYou):
        print(f'Bucket {MODEL_BUCKET_NAME} already exists.')

if __name__ == '__main__':
    create_model_storage_bucket()
