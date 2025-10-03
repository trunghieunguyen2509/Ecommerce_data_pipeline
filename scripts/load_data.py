from database import Database
import pandas as pd
from datetime import datetime
import sys

def clear_tables(db):
    """Clear existing data from tables"""
    print("\n🗑️  Clearing existing data...")
    
    try:
        cursor = db.conn.cursor()
        
        # Delete in correct order (orders first due to foreign keys)
        cursor.execute("DELETE FROM orders")
        cursor.execute("DELETE FROM customers")
        cursor.execute("DELETE FROM products")
        
        db.conn.commit()
        cursor.close()
        
        print("   ✅ Tables cleared successfully")
        return True
        
    except Exception as e:
        print(f"   ❌ Error clearing tables: {e}")
        db.conn.rollback()
        return False


def load_products(db):
    """Load unique products into products table"""
    
    print("\n📦 Loading products...")
    
    try:
        # Read CSV
        df = pd.read_csv('data/orders.csv')
        
        # Get unique products
        products = df[['product_id', 'product_name', 'category', 'unit_price']].drop_duplicates()
        
        print(f"   Found {len(products)} unique products")
        
        # Insert each product
        cursor = db.conn.cursor()
        
        insert_query = """
            INSERT INTO products (product_id, product_name, category, price)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (product_id) DO NOTHING
        """
        
        inserted = 0
        for _, row in products.iterrows():
            cursor.execute(insert_query, (
                int(row['product_id']),
                row['product_name'],
                row['category'],
                float(row['unit_price'])
            ))
            inserted += cursor.rowcount
        
        db.conn.commit()
        cursor.close()
        
        print(f"   ✅ Inserted {inserted} products")
        return inserted
        
    except Exception as e:
        print(f"   ❌ Error loading products: {e}")
        db.conn.rollback()
        raise


def load_customers(db):
    """Load unique customers into customers table"""
    
    print("\n👥 Loading customers...")
    
    try:
        # Read CSV
        df = pd.read_csv('data/orders.csv')
        
        # Get unique customers
        customers = df[['customer_id', 'customer_name', 'customer_email']].drop_duplicates()
        
        print(f"   Found {len(customers)} unique customers")
        
        # Insert each customer
        cursor = db.conn.cursor()
        
        insert_query = """
            INSERT INTO customers (customer_id, customer_name, customer_email)
            VALUES (%s, %s, %s)
            ON CONFLICT (customer_id) DO NOTHING
        """
        
        inserted = 0
        for _, row in customers.iterrows():
            cursor.execute(insert_query, (
                int(row['customer_id']),
                row['customer_name'],
                row['customer_email']
            ))
            inserted += cursor.rowcount
        
        db.conn.commit()
        cursor.close()
        
        print(f"   ✅ Inserted {inserted} customers")
        return inserted
        
    except Exception as e:
        print(f"   ❌ Error loading customers: {e}")
        db.conn.rollback()
        raise


def load_orders(db):
    """Load all orders into orders table"""
    
    print("\n🛒 Loading orders...")
    
    try:
        # Read CSV
        df = pd.read_csv('data/orders.csv')
        
        print(f"   Found {len(df)} orders")
        
        # Insert orders in batches for better performance
        cursor = db.conn.cursor()
        
        insert_query = """
            INSERT INTO orders (order_id, customer_id, product_id, quantity, 
                              unit_price, total_amount, order_date, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (order_id) DO NOTHING
        """
        
        batch_size = 1000
        total_inserted = 0
        
        for i in range(0, len(df), batch_size):
            batch = df.iloc[i:i + batch_size]
            
            for _, row in batch.iterrows():
                cursor.execute(insert_query, (
                    int(row['order_id']),
                    int(row['customer_id']),
                    int(row['product_id']),
                    int(row['quantity']),
                    float(row['unit_price']),
                    float(row['total_amount']),
                    pd.to_datetime(row['order_date']),
                    row['status']
                ))
                total_inserted += cursor.rowcount
            
            # Commit each batch
            db.conn.commit()
            print(f"   📊 Progress: {min(i + batch_size, len(df))}/{len(df)} orders")
        
        cursor.close()
        
        print(f"   ✅ Inserted {total_inserted} orders")
        return total_inserted
        
    except Exception as e:
        print(f"   ❌ Error loading orders: {e}")
        db.conn.rollback()
        raise


def verify_data(db):
    """Verify data was loaded correctly"""
    
    print("\n🔍 Verifying data load...")
    
    try:
        cursor = db.conn.cursor()
        
        # Check products
        cursor.execute("SELECT COUNT(*) FROM products")
        products_count = cursor.fetchone()[0]
        
        # Check customers
        cursor.execute("SELECT COUNT(*) FROM customers")
        customers_count = cursor.fetchone()[0]
        
        # Check orders
        cursor.execute("SELECT COUNT(*) FROM orders")
        orders_count = cursor.fetchone()[0]
        
        # Check orders with status
        cursor.execute("SELECT status, COUNT(*) FROM orders GROUP BY status")
        status_counts = cursor.fetchall()
        
        # Display results
        print(f"\n📊 Database Summary:")
        print(f"   Products:  {products_count:,} rows")
        print(f"   Customers: {customers_count:,} rows")
        print(f"   Orders:    {orders_count:,} rows")
        
        print(f"\n📋 Order Status Breakdown:")
        for status, count in status_counts:
            print(f"   {status}: {count:,} orders")
        
        # Sample data
        print(f"\n🔬 Sample Order:")
        cursor.execute("""
            SELECT o.order_id, c.customer_name, p.product_name, 
                   o.quantity, o.total_amount, o.order_date, o.status
            FROM orders o
            JOIN customers c ON o.customer_id = c.customer_id
            JOIN products p ON o.product_id = p.product_id
            LIMIT 1
        """)
        
        sample = cursor.fetchone()
        if sample:
            print(f"   Order ID: {sample[0]}")
            print(f"   Customer: {sample[1]}")
            print(f"   Product: {sample[2]}")
            print(f"   Quantity: {sample[3]}")
            print(f"   Total: ${sample[4]:,.2f}")
            print(f"   Date: {sample[5]}")
            print(f"   Status: {sample[6]}")
        
        cursor.close()
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error verifying data: {e}")
        return False


def check_csv_file():
    """Check if CSV file exists and is valid"""
    print("\n📄 Checking CSV file...")
    
    try:
        df = pd.read_csv('data/orders.csv')
        
        # Check required columns
        required_columns = [
            'order_id', 'customer_id', 'customer_name', 'customer_email',
            'product_id', 'product_name', 'category', 'quantity',
            'unit_price', 'total_amount', 'order_date', 'status'
        ]
        
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            print(f"   ❌ Missing columns: {', '.join(missing_columns)}")
            return False
        
        print(f"   ✅ CSV file valid ({len(df)} rows)")
        print(f"   📋 Columns: {', '.join(df.columns.tolist())}")
        
        return True
        
    except FileNotFoundError:
        print(f"   ❌ CSV file not found: data/orders.csv")
        return False
    except Exception as e:
        print(f"   ❌ Error reading CSV: {e}")
        return False


def main():
    """Main function to load all data"""
    
    print("=" * 60)
    print("🚀 E-COMMERCE DATA LOADER")
    print("=" * 60)
    
    # Check CSV file first
    if not check_csv_file():
        print("\n❌ Cannot proceed without valid CSV file")
        sys.exit(1)
    
    # Connect to database
    db = Database()
    if not db.connect():
        print("\n❌ Cannot connect to database")
        sys.exit(1)
    
    try:
        # Ask user if they want to clear existing data
        response = input("\n⚠️  Clear existing data? (y/n): ").lower()
        if response == 'y':
            if not clear_tables(db):
                raise Exception("Failed to clear tables")
        
        # Load data in correct order
        print("\n" + "=" * 60)
        print("📥 LOADING DATA")
        print("=" * 60)
        
        products_count = load_products(db)
        customers_count = load_customers(db)
        orders_count = load_orders(db)
        
        # Verify
        print("\n" + "=" * 60)
        print("✅ DATA VERIFICATION")
        print("=" * 60)
        
        if verify_data(db):
            print("\n" + "=" * 60)
            print("🎉 DATA LOAD COMPLETE!")
            print("=" * 60)
            print(f"\n✅ Successfully loaded:")
            print(f"   📦 {products_count} products")
            print(f"   👥 {customers_count} customers")
            print(f"   🛒 {orders_count} orders")
            print(f"\n💡 Run 'python scripts/query_data.py' to analyze the data")
        else:
            print("\n⚠️  Data verification failed")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Load cancelled by user")
        db.conn.rollback()
    except Exception as e:
        print(f"\n❌ Error during data load: {e}")
        print(f"   Rolling back changes...")
        db.conn.rollback()
        sys.exit(1)
    finally:
        db.disconnect()


if __name__ == "__main__":
    main()