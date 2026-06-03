import os
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# Get the database URL from environment - DO NOT hardcode credentials
database_url = os.environ.get('DATABASE_URL')

if not database_url:
    print("ERROR: DATABASE_URL environment variable not set.")
    print("Please set your DATABASE_URL as an environment variable:")
    print("export DATABASE_URL='your_postgresql_connection_string'")
    exit(1)

print(f"Testing database connection...")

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
