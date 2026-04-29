import kagglehub
import pandas as pd
import logging

from pandas.api.types import is_string_dtype
from iso639 import Lang

import src.language_helper as language_helper
import src.database_helper as database_helper

DATASET_PATH = "./data/top_rated_movies.csv"

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def get_dataset_as_df() -> pd.DataFrame:
    logger.info("Attempting to load dataset from local path")

    df = None

    try:
        df = pd.read_csv(DATASET_PATH)
    except FileNotFoundError:
        kagglehub.dataset_download("rosemeenshaikh/top-10000-tmdbs-highest-rated-movies", output_dir="./data")

        df = pd.read_csv(DATASET_PATH)

    logger.info(f"Dataset loaded successfully with shape: {df.shape}")

    return df

def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Starting dataset cleaning process")

    cleaned_df = df.copy()

    # Remove duplicates
    duplicate_count = cleaned_df.duplicated().sum()
    cleaned_df = cleaned_df.drop_duplicates()

    logger.info(f"Duplicates removed: {duplicate_count}")

    # Stripping whitespace from string columns
    cleaned_df = cleaned_df.apply(lambda x: x.str.strip() if x.dtype == "object" else x)

    # Clean rows with null values
    for column in cleaned_df.columns:
        if cleaned_df[column].isnull().sum() == 0:
            continue

        logger.info(f"Found null values in column: {column}")

        # From checking with df.info(), we can see that the only column with null values are these two columns: "release_date" and "overview".
        if column == "overview":
            cleaned_df[column] = cleaned_df[column].fillna("Unknown")
        elif column == "release_date":
            # Extreme date to indicate missing release date
            cleaned_df[column] = cleaned_df[column].fillna("1900-01-01")
        else:
            raise ValueError(f"Column '{column}' has unhandled null values.")

    # Convert language codes to their iso639 equivalent
    cleaned_df["original_language"] = cleaned_df["original_language"].apply(language_helper.convert_to_iso639)

    logger.info(f"Dataset cleaning completed successfully. New shape: {cleaned_df.shape}")

    return cleaned_df

def transform_dataset(df: pd.DataFrame) -> pd.DataFrame:
    logger.info("Starting dataset transformation process")

    transformed_df = df.copy()

    # Convert release_date to datetime
    transformed_df["release_date"] = pd.to_datetime(transformed_df["release_date"], errors="coerce")

    # Convert language code in dataset to human readable
    transformed_df["original_language"] = transformed_df["original_language"].apply(
        lambda x: "Undetermined" if x == "xx" else Lang(x).name
    )

    logger.info("Dataset transformation completed successfully")

    return transformed_df

def load_dataset(df: pd.DataFrame) -> None:
    logger.info("Starting dataset loading process")

    # Load the transformed dataset into the database
    conn = database_helper.get_database_connection()

    df.to_sql("target", conn, if_exists="append", index=False)

    conn.close()

    logger.info("Dataset loading completed successfully")

#### Main execution flow ####

def main():
    logger.info("Starting data processing pipeline")

    start_time = pd.Timestamp.now()

    df = get_dataset_as_df()
    df = clean_dataset(df)
    df = transform_dataset(df)

    # Create example target table in database
    database_helper.create_example_target()

    load_dataset(df)

    # Sample query for the now loaded dataset
    database_helper.sample_query()

    end_time = pd.Timestamp.now()
    elapsed_time = (end_time - start_time).total_seconds()

    logger.info(f"Data processing completed in {elapsed_time} seconds")

main()