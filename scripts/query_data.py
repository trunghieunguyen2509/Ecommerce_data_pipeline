from database import Database
import pandas as pd

def check_data():
    """Check if data exists in tables"""
    db = Database()
    if not db.connect():
        return
    
    print("\n🔍 Data Check:")
    
    # Check orders table
    query = "SELECT COUNT(*) FROM orders"
    result = db.fetch_all(query)
    order_count = result[0][0] if result else 0
    print(f"   Orders table: {order_count} rows")
    
    if order_count > 0:
        query = "SELECT * FROM orders LIMIT 5"
        results = db.fetch_all(query)
        print("\n   Sample orders:")
        for row in results:
            print(f"   {row}")
    else:
        print("   ⚠️  Orders table is EMPTY!")
    
    # Check customers table
    query = "SELECT COUNT(*) FROM customers"
    result = db.fetch_all(query)
    customer_count = result[0][0] if result else 0
    print(f"\n   Customers table: {customer_count} rows")
    
    # Check products table
    query = "SELECT COUNT(*) FROM products"
    result = db.fetch_all(query)
    product_count = result[0][0] if result else 0
    print(f"   Products table: {product_count} rows")
    
    db.disconnect()
    
    return order_count > 0


def run_analysis():
    """Run some basic analysis queries"""
    
    db = Database()
    if not db.connect():
        return
    
    print("\n📊 Running Analysis Queries...\n")
    
    # Query 1: Total revenue
    print("💰 Total Revenue:")
    query = "SELECT COALESCE(SUM(total_amount),0) as total_revenue FROM orders WHERE status = 'completed'"
    result = db.fetch_all(query)
    print(f"   ${result[0][0]:,.2f}\n")
    
    # Query 2: Revenue by category
    print("📦 Revenue by Category:")
    query = """
    SELECT p.category, 
           COUNT(o.order_id) as order_count,
           SUM(o.total_amount) as revenue
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    WHERE o.status = 'completed'
    GROUP BY p.category
    ORDER BY revenue DESC
    """
    results = db.fetch_all(query)
    if results:
        for row in results:
            print(f"   {row[0]}: {row[1]} orders, ${row[2]:,.2f}")
    else:
        print("   No data available")
    
    # Query 3: Top 5 customers
    print("\n🏆 Top 5 Customers by Revenue:")
    query = """
    SELECT c.customer_name,
           COUNT(o.order_id) as order_count,
           SUM(o.total_amount) as total_spent
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.status = 'completed'
    GROUP BY c.customer_id, c.customer_name
    ORDER BY total_spent DESC
    LIMIT 5
    """
    results = db.fetch_all(query)
    if results:
        for i, row in enumerate(results, 1):
            print(f"   {i}. {row[0]}: {row[1]} orders, ${row[2]:,.2f}")
    else:
        print("   No data available")
    
    # Query 4: Daily orders trend (last 7 days)
    print("\n📈 Daily Orders (Last 7 Days):")
    query = """
    SELECT DATE(order_date) as date,
           COUNT(*) as order_count,
           SUM(total_amount) as daily_revenue
    FROM orders
    WHERE order_date >= CURRENT_DATE - INTERVAL '7 days'
    GROUP BY DATE(order_date)
    ORDER BY date DESC
    """
    results = db.fetch_all(query)
    if results:
        for row in results:
            print(f"   {row[0]}: {row[1]} orders, ${row[2]:,.2f}")
    else:
        print("   No data available")
    
    db.disconnect()


if __name__ == "__main__":
    has_data = check_data()
    
    if has_data:
        run_analysis()
    else:
        print("\n❌ No data found in database!")
        print("   Please run your ETL script first to load data:")
        print("   python scripts/load_data.py")