import sqlite3
import pandas as pd

def get_database_connection():
    conn = sqlite3.connect('local_database.db')
    
    return conn

def create_example_target():
    conn = get_database_connection()
    cursor = conn.cursor()
    
    # This table will act as an example target for loading the cleaned and transformed dataset into a database.
    cursor.execute('''
        DROP TABLE IF EXISTS target
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS target (
            adult INTEGER,
            id INTEGER,
            original_language TEXT,
            original_title TEXT,
            overview TEXT,
            popularity REAL,
            release_date TIMESTAMP,
            title TEXT,
            vote_average INTEGER,
            vote_count INTEGER
        )
    ''')
    
    conn.commit()
    conn.close()

def sample_query():
    conn = get_database_connection()
    
    df_from_db = pd.read_sql(
        '''
            SELECT
                title,
                language
            FROM
                (
                    SELECT 
                        title,
                        original_language AS language,
                        RANK() OVER (PARTITION BY original_language ORDER BY vote_average DESC) AS rank
                    FROM
                        target
                    WHERE
                        original_language <> 'Undetermined'
                ) AS ranked
            WHERE
                rank = 1
            ORDER BY
                language
        ''',
        conn
    )
    
    print(df_from_db)

    conn.close()