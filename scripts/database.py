import psycopg2
from psycopg2.extras import execute_values
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Database:
    """Helper class to interact with PostgreSQL"""
    
    def __init__(self):
        self.connection_params = {
            'host': os.getenv('DB_HOST'),
            'port': os.getenv('DB_PORT'),
            'database': os.getenv('DB_NAME'),
            'user': os.getenv('DB_USER'),
            'password': os.getenv('DB_PASSWORD')
        }
        self.conn = None
        self.cursor = None
    
    def connect(self):
        """Create database connection"""
        try:
            self.conn = psycopg2.connect(**self.connection_params)
            self.cursor = self.conn.cursor()
            print("✅ Connected to database successfully!")
            return True
        except Exception as e:
            print(f"❌ Error connecting to database: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        print("✅ Disconnected from database")
    
    def execute_sql_file(self, filepath):
        """Execute SQL commands from a file"""
        try:
            with open(filepath, 'r') as f:
                sql_commands = f.read()
            
            self.cursor.execute(sql_commands)
            self.conn.commit()
            print(f"✅ Successfully executed: {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error executing SQL file: {e}")
            self.conn.rollback()
            return False
    
    def execute_query(self, query, params=None):
        """Execute a single query"""
        try:
            self.cursor.execute(query, params)
            self.conn.commit()
            return True
        except Exception as e:
            print(f"❌ Error executing query: {e}")
            self.conn.rollback()
            return False
    
    def fetch_all(self, query, params=None):
        """Execute query and fetch all results"""
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
            return None
    
    def bulk_insert(self, table_name, columns, data):
        """Insert multiple rows efficiently"""
        try:
            # Create placeholder string: (%s, %s, %s, ...)
            placeholders = ', '.join(['%s'] * len(columns))
            columns_str = ', '.join(columns)
            
            query = f"INSERT INTO {table_name} ({columns_str}) VALUES %s"
            
            execute_values(self.cursor, query, data)
            self.conn.commit()
            print(f"✅ Inserted {len(data)} rows into {table_name}")
            return True
        except Exception as e:
            print(f"❌ Error inserting data: {e}")
            self.conn.rollback()
            return False

# Test the connection
if __name__ == "__main__":
    db = Database()
    if db.connect():
        print("🎉 Database connection test successful!")
        db.disconnect()