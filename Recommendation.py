"""
=============================================================
FILE: recommendation.py
PURPOSE: Knowledge-based product recommendation engine.

CONCEPT EXPLAINED:
─────────────────────────────────────────────────────────────
This is NOT pattern mining between existing products.

The idea is:
  - Your store sells: Printer, Laptop, Smartphone, etc.
  - These are your CURRENT products.
  - The system recommends NEW products you should ADD
    based on what real-world customers typically buy
    alongside each of your existing products.

EXAMPLE:
  You sell → Printer
  System recommends → Ink Cartridge, A4 Paper, Toner Cartridge,
                      USB Printer Cable, Printer Stand
  These items are NOT in your store yet, but customers
  who buy Printers almost always need them!

This is called KNOWLEDGE-BASED RECOMMENDATION.
=============================================================
"""

PRODUCT_KNOWLEDGE_BASE = {

    "Printer": [
        {"name": "Ink Cartridge",        "reason": "Essential consumable — printers need ink to function",           "avg_price": 800,   "priority": "High"},
        {"name": "Toner Cartridge",      "reason": "Laser printer consumable, sold with almost every printer",       "avg_price": 2500,  "priority": "High"},
        {"name": "A4 Paper Ream",        "reason": "Customers always need paper with a printer",                     "avg_price": 350,   "priority": "High"},
        {"name": "USB Printer Cable",    "reason": "Required to connect printer to computer",                        "avg_price": 250,   "priority": "High"},
        {"name": "Printer Stand",        "reason": "Keeps desk organized, often bought with printer setup",          "avg_price": 1200,  "priority": "Medium"},
        {"name": "Photo Paper",          "reason": "Photo printing is a popular use case for home printers",         "avg_price": 600,   "priority": "Medium"},
        {"name": "Printer Cleaning Kit", "reason": "Maintenance product, ensures print quality",                     "avg_price": 400,   "priority": "Low"},
        {"name": "Surge Protector",      "reason": "Protects printer from power fluctuations",                       "avg_price": 900,   "priority": "Low"},
    ],

    "Laptop": [
        {"name": "Laptop Bag",           "reason": "First thing customers buy with a new laptop for protection",     "avg_price": 1500,  "priority": "High"},
        {"name": "Wireless Mouse",       "reason": "Most laptop users prefer external mouse for comfort",            "avg_price": 800,   "priority": "High"},
        {"name": "Laptop Charger",       "reason": "Backup charger is always in demand",                             "avg_price": 2000,  "priority": "High"},
        {"name": "Cooling Pad",          "reason": "Prevents overheating during long usage sessions",                "avg_price": 1200,  "priority": "High"},
        {"name": "Laptop Stand",         "reason": "Ergonomic accessory, very popular with laptop buyers",           "avg_price": 1800,  "priority": "Medium"},
        {"name": "USB Hub",              "reason": "Laptops have limited ports — USB hub solves this",               "avg_price": 900,   "priority": "Medium"},
        {"name": "External Hard Drive",  "reason": "For backup and extra storage",                                   "avg_price": 4500,  "priority": "Medium"},
        {"name": "Laptop Screen Cleaner","reason": "Maintenance product every laptop owner needs",                   "avg_price": 300,   "priority": "Low"},
        {"name": "Anti-Theft Lock",      "reason": "Security accessory for office/college laptop users",             "avg_price": 700,   "priority": "Low"},
    ],

    "Smartphone": [
        {"name": "Phone Case",           "reason": "Most purchased smartphone accessory — protection",               "avg_price": 400,   "priority": "High"},
        {"name": "Screen Protector",     "reason": "Customers buy this same day as the phone",                       "avg_price": 250,   "priority": "High"},
        {"name": "Fast Charger",         "reason": "Faster charging is a very common upgrade",                       "avg_price": 1200,  "priority": "High"},
        {"name": "Earphones",            "reason": "Most smartphones no longer include earphones in box",            "avg_price": 800,   "priority": "High"},
        {"name": "Power Bank",           "reason": "Essential for users on the go — high demand",                    "avg_price": 2000,  "priority": "High"},
        {"name": "Phone Stand/Holder",   "reason": "Used for video calls, navigation, and content watching",         "avg_price": 350,   "priority": "Medium"},
        {"name": "Bluetooth Earbuds",    "reason": "Wireless audio is the trend — strong upsell opportunity",        "avg_price": 2500,  "priority": "Medium"},
        {"name": "OTG Adapter",          "reason": "Connects USB devices to smartphone",                             "avg_price": 200,   "priority": "Medium"},
        {"name": "Pop Socket Grip",      "reason": "Popular phone accessory for grip and stand",                     "avg_price": 300,   "priority": "Low"},
        {"name": "Car Phone Mount",      "reason": "For customers who use navigation while driving",                  "avg_price": 500,   "priority": "Low"},
    ],

    "Tablet": [
        {"name": "Tablet Cover/Case",    "reason": "Protection case — sold with almost every tablet",                "avg_price": 700,   "priority": "High"},
        {"name": "Stylus Pen",           "reason": "Digital writing and drawing — very popular with tablets",        "avg_price": 1500,  "priority": "High"},
        {"name": "Tablet Stand",         "reason": "Hands-free viewing and reading",                                 "avg_price": 800,   "priority": "High"},
        {"name": "Bluetooth Keyboard",   "reason": "Turns tablet into a productivity device",                        "avg_price": 2000,  "priority": "Medium"},
        {"name": "Screen Protector",     "reason": "Larger screen means more to protect",                            "avg_price": 400,   "priority": "Medium"},
        {"name": "USB-C Hub",            "reason": "Expands connectivity options for the tablet",                    "avg_price": 1200,  "priority": "Medium"},
        {"name": "Tablet Charger",       "reason": "Spare/faster charger is always useful",                          "avg_price": 1000,  "priority": "Low"},
    ],

    "Camera": [
        {"name": "Memory Card (64GB)",   "reason": "Camera needs storage — customers always buy this together",      "avg_price": 800,   "priority": "High"},
        {"name": "Camera Bag",           "reason": "Protection and portability for camera equipment",                "avg_price": 2000,  "priority": "High"},
        {"name": "Extra Battery",        "reason": "Camera batteries drain fast — spare is essential",               "avg_price": 1500,  "priority": "High"},
        {"name": "Tripod",               "reason": "Stable shots — must-have camera accessory",                      "avg_price": 2500,  "priority": "High"},
        {"name": "Camera Lens Filter",   "reason": "UV and polarizer filters improve photo quality",                 "avg_price": 1200,  "priority": "Medium"},
        {"name": "Cleaning Kit",         "reason": "Lens and sensor cleaning — maintenance product",                 "avg_price": 500,   "priority": "Medium"},
        {"name": "HDMI Cable",           "reason": "To connect camera to TV for viewing photos",                     "avg_price": 400,   "priority": "Medium"},
        {"name": "Camera Strap",         "reason": "Comfort and security while carrying the camera",                 "avg_price": 600,   "priority": "Low"},
        {"name": "Remote Shutter",       "reason": "For timer shots and long exposures",                             "avg_price": 400,   "priority": "Low"},
    ],

    "Monitor": [
        {"name": "HDMI Cable",           "reason": "Required to connect monitor to computer/laptop",                 "avg_price": 400,   "priority": "High"},
        {"name": "DisplayPort Cable",    "reason": "High-quality connection for gaming/professional monitors",       "avg_price": 600,   "priority": "High"},
        {"name": "Monitor Stand/Arm",    "reason": "Ergonomic height adjustment — very popular upgrade",             "avg_price": 3000,  "priority": "High"},
        {"name": "Screen Cleaning Kit",  "reason": "Monitor screens need regular cleaning",                         "avg_price": 300,   "priority": "Medium"},
        {"name": "Anti-Glare Filter",    "reason": "Reduces eye strain — popular with office monitor buyers",        "avg_price": 1500,  "priority": "Medium"},
        {"name": "Monitor Light Bar",    "reason": "Reduces eye strain for late-night work",                         "avg_price": 2000,  "priority": "Medium"},
        {"name": "Cable Management Kit", "reason": "Keeps desk tidy — often bought with monitor setup",              "avg_price": 400,   "priority": "Low"},
    ],

    "Keyboard": [
        {"name": "Wireless Mouse",       "reason": "Keyboard + Mouse is the classic combo — always sold together",   "avg_price": 800,   "priority": "High"},
        {"name": "Mouse Pad",            "reason": "Essential desk accessory with every keyboard/mouse setup",       "avg_price": 350,   "priority": "High"},
        {"name": "Keyboard Cover",       "reason": "Dustproof protection for keyboard",                              "avg_price": 300,   "priority": "Medium"},
        {"name": "Wrist Rest",           "reason": "Ergonomic accessory for long typing sessions",                   "avg_price": 600,   "priority": "Medium"},
        {"name": "USB Hub",              "reason": "Extra ports needed alongside keyboard setup",                    "avg_price": 900,   "priority": "Medium"},
        {"name": "Keycap Puller Set",    "reason": "For mechanical keyboard enthusiasts — cleaning and customizing", "avg_price": 400,   "priority": "Low"},
        {"name": "Desk Organizer",       "reason": "Complete desk setup — cable and stationery management",          "avg_price": 800,   "priority": "Low"},
    ],

    "Mouse": [
        {"name": "Mouse Pad",            "reason": "Every mouse user needs a mousepad for smooth movement",          "avg_price": 350,   "priority": "High"},
        {"name": "Wireless Keyboard",    "reason": "Mouse and keyboard are always sold as a pair",                   "avg_price": 1500,  "priority": "High"},
        {"name": "USB Hub",              "reason": "Wired mouse takes a USB port — hub needed for more devices",     "avg_price": 900,   "priority": "Medium"},
        {"name": "Mouse Bungee",         "reason": "Cable management for wired mouse — popular with gamers",         "avg_price": 500,   "priority": "Medium"},
        {"name": "Mouse Wrist Rest",     "reason": "Ergonomic comfort for long mouse usage",                         "avg_price": 500,   "priority": "Low"},
        {"name": "Extra USB Receiver",   "reason": "Replacement dongle for wireless mouse",                          "avg_price": 300,   "priority": "Low"},
    ],

    "Smartwatch": [
        {"name": "Extra Watch Strap",    "reason": "Customers love switching straps — top accessory for smartwatches","avg_price": 600,  "priority": "High"},
        {"name": "Smartwatch Charger",   "reason": "Backup/travel charger — in high demand",                         "avg_price": 800,  "priority": "High"},
        {"name": "Screen Protector",     "reason": "Protects the watch display from scratches",                      "avg_price": 200,  "priority": "High"},
        {"name": "Watch Stand/Dock",     "reason": "Charging dock — keeps the watch organized on desk",              "avg_price": 700,  "priority": "Medium"},
        {"name": "Watch Cleaning Kit",   "reason": "Maintenance product for watch and strap hygiene",                "avg_price": 300,  "priority": "Low"},
        {"name": "Fitness Tracker Band", "reason": "Complementary wearable for health tracking",                     "avg_price": 3000, "priority": "Low"},
    ],
}


def get_recommendations_for_product(product: str, priority_filter: str = "All") -> list:
    """Return recommended accessories for a single product."""
    recs = PRODUCT_KNOWLEDGE_BASE.get(product, [])
    if priority_filter != "All":
        recs = [r for r in recs if r["priority"] == priority_filter]
    return recs


def get_gap_recommendations(vendor_products: list) -> list:
    """
    ★ CORE FEATURE ★
    Given vendor's current product list, return all related
    products they should add to their store.
    Sorted by priority: High first.
    """
    seen_names = set()
    all_recommendations = []
    priority_order = {"High": 0, "Medium": 1, "Low": 2}

    for product in vendor_products:
        recs = PRODUCT_KNOWLEDGE_BASE.get(product, [])
        for rec in recs:
            if rec["name"] not in seen_names:
                seen_names.add(rec["name"])
                all_recommendations.append({**rec, "triggered_by": product})

    all_recommendations.sort(key=lambda x: priority_order.get(x["priority"], 99))
    return all_recommendations


def get_all_supported_products() -> list:
    """Return all products that have a knowledge base entry."""
    return list(PRODUCT_KNOWLEDGE_BASE.keys())