from datetime import datetime
import time
import json
import random
from pathlib import Path
from uuid import uuid4


project_dir = Path(__file__).resolve().parent.parent


# Product-Category Mapping
product_groups = {
    'Electronics': [
        'Laptop', 'iPhone', 'Headphones', 'Smartwatch',
        'Tablet', 'Keyboard', 'Mouse', 'Monitor'
    ],
    'Fashion': [
        'Shoes', 'T-Shirts', 'Jeans', 'Jacket',
        'Backpack', 'Sunglasses', 'Watch', 'Wallet'
    ],
    'Home Appliances': [
        'Refrigerator', 'Microwave',
        'Washing Machine', 'Air Conditioner'
    ]
}



'''
Example record
{
  "order_id": "ORD101",
  "customer_id": "C101",
  "product": "Laptop",
  "category": "Electronics",
  "quantity": 2,
  "price": 45000,
  "event_time": "2026-11-26T19:30:00"
}

'''

# Flatten and create reverse mapping
products = []
product_category_map = {}
for category, product_list in product_groups.items():
    for product in product_list:
        products.append(product)
        product_category_map[product]=category



# Generate order dictionary, convert to json and place to file.
for i, product in enumerate(products, start=1):

    sample_data = {
        'order_id' : f'ORD{i:03d}',
        'customer_id' : f'C{i:03d}',
        'product' : product,
        'category' : product_category_map[product],
        'quantity' : random.randint(1,10),
        'price' : random.randint(10000,100000),
        'event_time' : datetime.now().isoformat()
    }

    # Convert sample_data to json
    # Place this json to a file
    # Spark's file source ignores paths it has already processed. Use a fresh
    # filename each run so generated orders are picked up after a restart.
    filepath = project_dir / "data" / "incoming" / f'batch_{datetime.now():%Y%m%d_%H%M%S}_{uuid4().hex[:8]}_{i:04d}.json'
    with open(filepath, 'w' , encoding="utf-8") as f:
        json.dump(sample_data,f,indent=4)


    time.sleep(1)

    # if i==3:
    #     break

# print(sample_data_list)





    

