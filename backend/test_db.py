import os
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# Set the environment variable for the database URL
os.environ['DATABASE_URL'] = 'postgresql://neondb_owner:npg_x2R4PlQjJvia@ep-morning-pond-ahuy85rx-pooler.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require'

# Get the database URL from environment
database_url = os.environ.get('DATABASE_URL')

print(f"Testing database connection to: {database_url}")

try:
    # Create engine
    engine = create_engine(database_url)

    # Test the connection
    with engine.connect() as connection:
        result = connection.execute("SELECT 1")
        print("Database connection successful!")
        print(f"Query result: {result.fetchone()}")

except SQLAlchemyError as e:
    print(f"Database connection failed: {e}")
except Exception as e:
    print(f"Error: {e}")