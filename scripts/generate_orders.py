from faker import Faker
import pandas as pd
from datetime import datetime, timedelta
import random
import os

# Initialize Faker
fake = Faker()

# Product catalog
PRODUCTS = [
    {"product_id": 1, "product_name": "Laptop", "category": "Electronics", "price": 999.99},
    {"product_id": 2, "product_name": "Headphones", "category": "Electronics", "price": 149.99},
    {"product_id": 3, "product_name": "Coffee Maker", "category": "Home", "price": 79.99},
    {"product_id": 4, "product_name": "Running Shoes", "category": "Sports", "price": 89.99},
    {"product_id": 5, "product_name": "Yoga Mat", "category": "Sports", "price": 29.99},
    {"product_id": 6, "product_name": "Desk Chair", "category": "Furniture", "price": 299.99},
    {"product_id": 7, "product_name": "Monitor", "category": "Electronics", "price": 349.99},
    {"product_id": 8, "product_name": "Keyboard", "category": "Electronics", "price": 79.99},
]

def generate_orders(num_orders=1000):
    """Generate fake e-commerce orders"""
    
    orders = []
    
    for i in range(num_orders):
        # Random date in the last 30 days
        order_date = datetime.now() - timedelta(days=random.randint(0, 30))
        
        # Pick a random product
        product = random.choice(PRODUCTS)
        
        # Random quantity (1-5 items)
        quantity = random.randint(1, 5)
        
        # Calculate total
        total_amount = product['price'] * quantity
        
        # Create order
        order = {
            'order_id': i + 1,
            'customer_id': random.randint(1, 200),  # 200 unique customers
            'customer_name': fake.name(),
            'customer_email': fake.email(),
            'product_id': product['product_id'],
            'product_name': product['product_name'],
            'category': product['category'],
            'quantity': quantity,
            'unit_price': product['price'],
            'total_amount': round(total_amount, 2),
            'order_date': order_date.strftime('%Y-%m-%d %H:%M:%S'),
            'status': random.choice(['completed', 'completed', 'completed', 'pending', 'cancelled'])
        }
        
        orders.append(order)
    
    return pd.DataFrame(orders)

def save_to_csv(df, filename='orders.csv'):
    """Save orders to CSV file"""
    
    # Create data folder if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    filepath = f'data/{filename}'
    df.to_csv(filepath, index=False)
    print(f"✅ Generated {len(df)} orders")
    print(f"✅ Saved to {filepath}")
    
    return filepath

if __name__ == "__main__":
    # Generate 1000 orders
    orders_df = generate_orders(1000)
    
    # Show first few rows
    print("\n📊 Sample Orders:")
    print(orders_df.head())
    
    # Show some statistics
    print("\n📈 Summary Statistics:")
    print(f"Total Orders: {len(orders_df)}")
    print(f"Total Revenue: ${orders_df['total_amount'].sum():,.2f}")
    print(f"Average Order Value: ${orders_df['total_amount'].mean():.2f}")
    print(f"\nOrders by Status:")
    print(orders_df['status'].value_counts())
    
    # Save to CSV
    save_to_csv(orders_df)