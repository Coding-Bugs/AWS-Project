import boto3
import os
import logging
logger = logging.getLogger("S3 Module")

def list_buckets(region:str="us-east-2"):
    try:
        s3 = boto3.client('s3', region)
        response = s3.list_buckets()

        # Output the bucket names
        print('Existing buckets:')
        for bucket in response['Buckets']:
            print(f'  * {bucket["Name"]}')

    except Exception as err:
        logging.error(err)
        return False

    return True


def create_bucket(bucket_name:str, region:str="us-east-2"):
    
    # Creates bucket in region
    try:
        # Connect to S3
        s3 = boto3.client('s3')
        # Create bucket with name and region
        response = s3.create_bucket(Bucket=bucket_name, CreateBucketConfiguration={'LocationConstraint': region})
        # Log response
        logging.debug(response)

    except Exception as err:
        logging.error(err)
        return False
    
    return True


def upload_file(file_path:str, bucket:str, remote_name:str=None):

    # If no remote file name was not specified, use file's name
    if remote_name is None:
        remote_name = os.path.basename(file_path)

    # Upload the file to specified bucket with remote file name
    try:
        # Connect to S3
        s3 = boto3.client('s3')
        # Download file
        response = s3.upload_file(file_path, bucket, remote_name)
        # Log response
        logging.debug(response)

    except Exception as err:
        logging.error(err)
        return False
    
    return True


def download_file(remote_name:str, bucket:str, file_path:str=None):
    # Download object from S3 to filepath
    
    # If no local file path was not specified, use remote file's name
    if file_path is None:
        file_path = os.path.basename(remote_name)

    # Download the remote file from specified bucket to local file path
    try:
        # Connect to S3
        s3 = boto3.client('s3')
        # Download file
        response = s3.download_file(bucket, remote_name, file_path)
        # Log response
        logging.debug(response)

    except Exception as err:
        logging.error(err)
        return False
    
    return True


if __name__ == "__main__":
    list_buckets()