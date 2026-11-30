"""Seed exercise catalogue into MongoDB from data/exercises_train.csv."""

import numpy as np
import pandas as pd
from pymongo import MongoClient
import os
import config

def seed():
    uri = os.environ.get("MONGODB_URI")
    if not uri:
        print("MONGODB_URI is not set in .env")
        return

    db_name = os.environ.get("MONGODB_DATABASE", "fit_advisor")
    collection_name = os.environ.get("MONGODB_EXERCISE_COLLECTION", "exercises_train")

    print(f"Connecting to MongoDB database: {db_name}...")
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    db = client[db_name]
    collection = db[collection_name]

    count = collection.count_documents({})
    if count > 0:
        print(f"Collection '{collection_name}' already contains {count} exercises.")
        return

    csv_path = os.path.join(os.path.dirname(__file__), "data", "exercises_train.csv")
    if not os.path.exists(csv_path):
        print(f"CSV file not found at: {csv_path}")
        return

    print(f"Loading exercises from {csv_path}...")
    df = pd.read_csv(csv_path)
    df = df.replace({np.nan: None})
    records = df.to_dict("records")

    collection.insert_many(records)
    print(f"Successfully inserted {len(records)} exercises into '{collection_name}'.")

if __name__ == "__main__":
    seed()
