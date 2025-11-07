import boto3
import os
import pandas as pd
import json
from decimal import Decimal

import logging
logger = logging.getLogger("DynamoDB Module")   

def upload_data(file_path:str="housing.csv") -> bool:
    # Ensure data csv exists on local machine
    if not os.path.exists(file_path):
        logger.error("Local file does not exist")
        return False
    
    # Load CSV into DataFrame
    df = pd.read_csv("housing.csv")

    # Drop NaN rows
    cleaned_df = df.dropna()
    

    # Get unique values of ocean_proximity column
    ocean_prox = cleaned_df["ocean_proximity"].drop_duplicates()
    ocean_prox.reset_index(drop=True, inplace=True)

    # Upload data to the ocean_proximity table
    dynamodb = boto3.resource("dynamodb")
    try:
        ocean_table = dynamodb.Table("ocean_proximity")
        ocean_table.wait_until_exists()
        # Using batch writer reduces API calls
        with ocean_table.batch_writer() as ocean_batch:
            for index, row in ocean_prox.items():
                item = {
                    "index" : int(index),
                    "proximity" : str(row)
                }
                ocean_batch.put_item(Item=item)
                logger.info(f"Added {int(index)} to ocean table")
    
    except Exception as err:
        logging.error("Exception trying to put item into ocean_proximity table.")
        logging.error(err)
        return False
    
    # Replace ocean_proximity categorical data with PK from ocean_proximity table
    mapping = {v : int(k) for k,v in ocean_prox.items()}
    pd.options.mode.copy_on_write = True 
    cleaned_df["ocean_proximity"] = df["ocean_proximity"].apply(lambda x: mapping[x]).astype(int)

    # Upload data to the housing table
    try:
        housing_table = dynamodb.Table("housing")
        housing_table.wait_until_exists()
        # Using batch writer reduces API calls
        with housing_table.batch_writer() as housing_batch:
            for index, row in cleaned_df.iterrows():
                item = row.to_dict()
                # Clean up datatypes
                item["index"] = int(index)
                item["ocean_proximity"] = int(index)
                
                # Convert Float to Decimal
                item = json.loads(json.dumps(item), parse_float=Decimal)
                housing_batch.put_item(Item=item)
                logger.info(f"Added {int(index)} to housing table")

    except Exception as err:
        logging.error("Exception trying to put item into housing table.")
        logging.error(err)
        return False
    return True


def create_housing_tables() -> bool:
    # Create Dynamodb Client
    dynamodb = boto3.client("dynamodb")
    try:
        existing_tables = dynamodb.list_tables()["TableNames"]
    except Exception as err:
        logging.error("Exception trying to get existing tables")
        logging.error(err)
        return False

    try:
        ocean_table_name = "ocean_proximity"
        # Create table if doesn"t exist
        if ocean_table_name not in existing_tables:
            logging.info("ocean_proximity table did not exist; creating it.")
            ocean_table = dynamodb.create_table(
                # Define primary (partition) key type
                AttributeDefinitions=[
                    {
                        "AttributeName": "index",
                        "AttributeType": "N"
                    },
                ],
                # Name of table
                TableName=ocean_table_name,
                # Define primary (partition) key
                KeySchema=[
                    {
                        "AttributeName": "index",
                        "KeyType": "HASH"
                    }
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
        else:
            logging.info("ocean_proximity table already exists.")
    except Exception as err:
        logging.error("Exception trying to create ocean_proximity table")
        logging.error(err)
    
    # Create Table for housing data
    try:
        housing_table_name = "housing"
        # Create table if doesn"t exist
        if housing_table_name not in existing_tables:
            logging.info("housing table did not exist; creating it.")
            housing_table = dynamodb.create_table(
                # Define primary (partition) key type
                AttributeDefinitions=[
                    {
                        "AttributeName": "index",
                        "AttributeType": "N"
                    },
                ],
                # Name of table
                TableName=housing_table_name,
                # Define primary (partition) key
                KeySchema=[
                    {
                        "AttributeName": "index",
                        "KeyType": "HASH"
                    }
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
        else:
            logging.info("housing table already exists.")
        
    except Exception as err:
        logging.error("Exception trying to create housing table")
        logging.error(err)
        return False
    
    return True

def get_random_sample_data(n:int=10):
    # Load CSV into DataFrame
    df = pd.read_csv("housing.csv")

    # Drop NaN rows
    cleaned_df = df.dropna()

    # Get random sample of rows and get their indexes (Primary keys)
    random_indexes = cleaned_df.sample(n).index
    print(random_indexes)
    random_keys = {"housing" : { "Keys" : [{"index" : index} for index in random_indexes]}}
    
    dynamodb = boto3.resource("dynamodb")

    try:
        # Batch get items from the dictionary of keys
        response = dynamodb.batch_get_item(RequestItems=random_keys)
        
        items = response['Responses']
        print("BatchGetItem succeeded:")
        from pprint import pprint
        pprint(items)
    except Exception as err:
        logging.error("Exception trying to retreive items from housing table.")
        logging.error(f"{random_keys}")
        logging.error(err)
        return False

    return True


if __name__ == "__main__":
    logging.basicConfig()
    logging.root.setLevel(logging.INFO)
    # create_success = create_housing_tables()
    # print(f"{create_success=}")

    # upload_success,  = upload_data()
    # print(f"{upload_success=}")

    retreive_success = get_random_sample_data()
    print(f"{retreive_success=}")