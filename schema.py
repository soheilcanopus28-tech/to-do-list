import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
db_url = os.getenv('DATA_BASE')


def db_tables():
    conn = psycopg2.connect(db_url)
    cursor = conn.cursor()

    # slots table
    cursor.execute(
        '''
        CREATE TABLE IF NOT EXISTS slots (
        id SERIAL PRIMARY KEY ,
        user_id TEXT ,
        slot_name TEXT ,
        slot_date DATETIME ,
        slot_time TEXT 
        ) 
        '''
    )





    conn.commit()
    conn.close()



if __name__ == '__main__':
    db_tables()
    print('tables created successfuly.')

    
