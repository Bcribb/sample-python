# sample-python

As my Python experience tends to be professional I can't share that code here. Instead I've opted to provide this as a small repo which has a basic data pipleline I have constructed from this [Kaggle dataset](https://www.kaggle.com/code/lalit7881/tmdb-top-10k-rated-movies-eda/notebook). The dataset is centred around top movies from IMDB.

As this is a small sample I have opted to keep it simple contained within the src/main.py file. This files executes as follows:

1. Pull the Kaggle dataset
2. Load the dataset into a Pandas dataframe
3. Clean the dataset using Pandas (remove duplicates, handle NaNs, convert languages to ISO639 standard, etc)
4. Transform data using Pandas (coerce dates from strings, convert language to human readable)
5. Load the data into a local Sqlite database
6. Perform a simple query against this database (pulls the top ranked movie per language)

## Pre-requisities

1. Python version >= 3.14

## To execute

To run:

1. Run "python -m pip install ."
2. Run "python -m src.main"