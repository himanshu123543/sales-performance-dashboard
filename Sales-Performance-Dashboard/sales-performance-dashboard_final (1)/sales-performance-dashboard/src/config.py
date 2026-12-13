"""Shared paths and reference mappings for the Sales Performance Dashboard project."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
REF = ROOT / "data" / "reference"
REPORTS = ROOT / "reports"
CHARTS = REPORTS / "charts"
SQL_RESULTS = REPORTS / "sql_results"
DB_PATH = ROOT / "data" / "sales.db"

REGIONS = ["Central", "East", "North", "South", "West"]
SEGMENTS = ["Consumer", "Corporate", "Small Business"]

# state -> (region, [cities])
GEOGRAPHY = {
    "Delhi":          ("North",   ["New Delhi", "Dwarka"]),
    "Uttar Pradesh":  ("North",   ["Lucknow", "Ghaziabad", "Noida"]),
    "Punjab":         ("North",   ["Ludhiana", "Amritsar"]),
    "Haryana":        ("North",   ["Gurugram", "Faridabad"]),
    "Karnataka":      ("South",   ["Bengaluru", "Mysuru"]),
    "Tamil Nadu":     ("South",   ["Chennai", "Coimbatore"]),
    "Kerala":         ("South",   ["Kochi", "Thiruvananthapuram"]),
    "Telangana":      ("South",   ["Hyderabad", "Warangal"]),
    "West Bengal":    ("East",    ["Kolkata", "Howrah"]),
    "Odisha":         ("East",    ["Bhubaneswar", "Cuttack"]),
    "Bihar":          ("East",    ["Patna", "Gaya"]),
    "Maharashtra":    ("West",    ["Mumbai", "Pune"]),
    "Gujarat":        ("West",    ["Ahmedabad", "Surat"]),
    "Rajasthan":      ("West",    ["Jaipur", "Jodhpur"]),
    "Madhya Pradesh": ("Central", ["Bhopal", "Indore"]),
    "Chhattisgarh":   ("Central", ["Raipur", "Bilaspur"]),
}
STATE_REGION = {s: v[0] for s, v in GEOGRAPHY.items()}

# category -> sub_category -> [(product name, list price in Rs.)]
PRODUCTS = {
    "Electronics": {
        "Mobiles":     [("Redmi Note Smartphone", 14999), ("Samsung Galaxy M Phone", 17999), ("Realme Narzo Phone", 12999)],
        "Audio":       [("boAt Rockerz Headphones", 1499), ("JBL Bluetooth Speaker", 3499), ("Noise Earbuds", 1999)],
        "Accessories": [("Fast Charger 33W", 799), ("Power Bank 20000mAh", 1799), ("USB-C Cable", 299)],
    },
    "Fashion": {
        "Menswear":    [("Men Cotton T-Shirt", 599), ("Men Slim Jeans", 1799), ("Men Formal Shirt", 1299)],
        "Womenswear":  [("Women Kurti", 999), ("Women Saree", 2499), ("Women Leggings", 499)],
        "Footwear":    [("Running Shoes", 2499), ("Casual Sneakers", 1999), ("Sandals", 699)],
    },
    "Home & Kitchen": {
        "Appliances":  [("Mixer Grinder", 3299), ("Electric Kettle", 1199), ("Air Fryer", 5499)],
        "Furnishing":  [("Cotton Bedsheet", 899), ("Curtain Set", 1299), ("Cushion Covers", 499)],
        "Cookware":    [("Non-stick Pan", 999), ("Pressure Cooker 5L", 1899), ("Steel Lunch Box", 599)],
    },
    "Beauty & Personal Care": {
        "Skincare":    [("Face Wash", 249), ("Sunscreen SPF50", 449), ("Moisturizer", 399)],
        "Haircare":    [("Shampoo 650ml", 449), ("Hair Oil", 299), ("Hair Dryer", 1299)],
        "Grooming":    [("Trimmer", 1499), ("Perfume", 999), ("Razor Kit", 399)],
    },
    "Sports & Fitness": {
        "Gym":         [("Yoga Mat", 699), ("Dumbbell Set 10kg", 1999), ("Resistance Bands", 499)],
        "Outdoor":     [("Cricket Bat", 2299), ("Football", 899), ("Badminton Racket", 1199)],
        "Wearables":   [("Fitness Band", 2499), ("Smart Watch", 3999), ("Water Bottle 1L", 349)],
    },
}
CATEGORY_MARGIN = {"Electronics": 0.14, "Fashion": 0.38, "Home & Kitchen": 0.28,
                   "Beauty & Personal Care": 0.42, "Sports & Fitness": 0.30}
