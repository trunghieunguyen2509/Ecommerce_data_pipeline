from database import Database
import os

def setup_database():
    """Create all database tables"""
    
    print("🚀 Setting up database...")
    
    # Connect to database
    db = Database()
    if not db.connect():
        return False
    
    # Execute table creation script
    sql_file = 'sql/create_tables.sql'
    
    if not os.path.exists(sql_file):
        print(f"❌ SQL file not found: {sql_file}")
        return False
    
    success = db.execute_sql_file(sql_file)
    
    if success:
        print("🎉 Database setup complete!")
        
        # Verify tables were created
        query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public'
        ORDER BY table_name;
        """
        
        tables = db.fetch_all(query)
        print("\n📊 Tables created:")
        for table in tables:
            print(f"  - {table[0]}")
    
    db.disconnect()
    return success

if __name__ == "__main__":
    setup_database()