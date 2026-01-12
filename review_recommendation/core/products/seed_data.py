from .models import Category, Product
import random

PRODUCTS = {
    "Electronics": [
        "Smartphone", "Laptop", "Bluetooth Speaker", "Smart Watch",
        "Wireless Earbuds", "Gaming Mouse", "Mechanical Keyboard",
        "Monitor", "Power Bank", "Router", "Tablet", "Webcam",
        "Headphones", "Printer", "External Hard Disk",
        "SSD Drive", "VR Headset", "Smart TV", "Soundbar", "Camera"
    ],
    "Fashion": [
        "Men T-Shirt", "Women Kurti", "Jeans", "Sneakers",
        "Formal Shoes", "Handbag", "Sunglasses", "Wrist Watch",
        "Hoodie", "Jacket", "Saree", "Ethnic Wear",
        "Cap", "Belt", "Wallet", "Scarf",
        "Heels", "Sandals", "Track Pants", "Shorts"
    ],
    "Home Appliances": [
        "Mixer Grinder", "Microwave Oven", "Washing Machine",
        "Refrigerator", "Water Purifier", "Vacuum Cleaner",
        "Air Conditioner", "Room Heater", "Induction Stove",
        "Iron Box", "Electric Kettle", "Toaster",
        "Ceiling Fan", "Table Fan", "Dishwasher",
        "Rice Cooker", "Coffee Maker", "Juicer", "Chimney", "Inverter"
    ],
    "Beauty & Personal Care": [
        "Face Wash", "Moisturizer", "Sunscreen", "Hair Oil",
        "Shampoo", "Conditioner", "Lip Balm",
        "Perfume", "Body Lotion", "Face Serum",
        "Makeup Kit", "Foundation", "Kajol",
        "Trimmer", "Hair Dryer", "Straightener",
        "Beard Oil", "Face Mask", "Scrub", "Toner"
    ],
    "Sports & Fitness": [
        "Yoga Mat", "Dumbbells", "Resistance Bands",
        "Skipping Rope", "Treadmill", "Exercise Cycle",
        "Cricket Bat", "Football", "Badminton Racket",
        "Tennis Ball", "Gym Gloves", "Wrist Support",
        "Knee Cap", "Protein Shaker", "Running Shoes",
        "Sports Bottle", "Pull-up Bar", "Ab Roller",
        "Foam Roller", "Punching Bag"
    ]
}

def run():
    for category_name, items in PRODUCTS.items():
        category, _ = Category.objects.get_or_create(name=category_name)

        for item in items:
            Product.objects.create(
                name=item,
                category=category,
                price=random.randint(499, 9999),
                description=f"High quality {item} suitable for daily use.",
                is_active=True
            )
