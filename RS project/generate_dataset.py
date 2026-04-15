import pandas as pd
import random
import numpy as np

# More accurate real-world price mapping (Price in INR)
model_details = {
    'Maruti': {
        'Swift': {'price': (650000, 950000), 'fuel': ['Petrol', 'CNG'], 'body': 'Hatchback'},
        'Baleno': {'price': (700000, 1000000), 'fuel': ['Petrol', 'CNG'], 'body': 'Hatchback'},
        'Wagon R': {'price': (550000, 750000), 'fuel': ['Petrol', 'CNG'], 'body': 'Hatchback'},
        'Alto K10': {'price': (400000, 600000), 'fuel': ['Petrol', 'CNG'], 'body': 'Hatchback'},
        'Brezza': {'price': (850000, 1450000), 'fuel': ['Petrol', 'CNG'], 'body': 'SUV'},
        'Grand Vitara': {'price': (1100000, 2050000), 'fuel': ['Petrol', 'Hybrid'], 'body': 'SUV'},
        'Dzire': {'price': (650000, 950000), 'fuel': ['Petrol', 'CNG'], 'body': 'Sedan'},
        'Ertiga': {'price': (880000, 1350000), 'fuel': ['Petrol', 'CNG'], 'body': 'MUV'},
        'Fronx': {'price': (750000, 1300000), 'fuel': ['Petrol', 'CNG'], 'body': 'SUV'},
        'Jimny': {'price': (1270000, 1480000), 'fuel': ['Petrol'], 'body': 'SUV'},
        'Invicto': {'price': (2500000, 2900000), 'fuel': ['Hybrid'], 'body': 'MUV'}
    },
    'Hyundai': {
        'i20': {'price': (700000, 1150000), 'fuel': ['Petrol'], 'body': 'Hatchback'},
        'Grand i10 Nios': {'price': (590000, 850000), 'fuel': ['Petrol', 'CNG'], 'body': 'Hatchback'},
        'Creta': {'price': (1100000, 2050000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'Venue': {'price': (790000, 1350000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'Verna': {'price': (1100000, 1750000), 'fuel': ['Petrol'], 'body': 'Sedan'},
        'Exter': {'price': (610000, 1050000), 'fuel': ['Petrol', 'CNG'], 'body': 'SUV'},
        'Ioniq 5': {'price': (4600000, 4800000), 'fuel': ['Electric'], 'body': 'SUV'}
    },
    'Tata': {
        'Nexon': {'price': (810000, 1550000), 'fuel': ['Petrol', 'Diesel', 'CNG'], 'body': 'SUV'},
        'Punch': {'price': (610000, 1050000), 'fuel': ['Petrol', 'CNG'], 'body': 'SUV'},
        'Altroz': {'price': (665000, 1080000), 'fuel': ['Petrol', 'Diesel', 'CNG'], 'body': 'Hatchback'},
        'Harrier': {'price': (1550000, 2650000), 'fuel': ['Diesel'], 'body': 'SUV'},
        'Safari': {'price': (1620000, 2750000), 'fuel': ['Diesel'], 'body': 'SUV'},
        'Tiago EV': {'price': (800000, 1200000), 'fuel': ['Electric'], 'body': 'Hatchback'},
        'Nexon EV': {'price': (1450000, 1950000), 'fuel': ['Electric'], 'body': 'SUV'},
        'Punch EV': {'price': (1100000, 1550000), 'fuel': ['Electric'], 'body': 'SUV'}
    },
    'Mahindra': {
        'Scorpio-N': {'price': (1350000, 2450000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'Thar': {'price': (1130000, 1760000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'XUV700': {'price': (1400000, 2750000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'Bolero': {'price': (990000, 1100000), 'fuel': ['Diesel'], 'body': 'SUV'},
        'XUV300': {'price': (800000, 1480000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'}
    },
    'Toyota': {
        'Fortuner': {'price': (3350000, 5150000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'Innova Hycross': {'price': (1900000, 3100000), 'fuel': ['Petrol', 'Hybrid'], 'body': 'MUV'},
        'Glanza': {'price': (685000, 1000000), 'fuel': ['Petrol', 'CNG'], 'body': 'Hatchback'},
        'Urban Cruiser Hyryder': {'price': (1110000, 2020000), 'fuel': ['Petrol', 'CNG', 'Hybrid'], 'body': 'SUV'},
        'Land Cruiser': {'price': (21000000, 21500000), 'fuel': ['Diesel'], 'body': 'SUV'}
    },
    'Honda': {
        'City': {'price': (1180000, 1650000), 'fuel': ['Petrol'], 'body': 'Sedan'},
        'Amaze': {'price': (720000, 1000000), 'fuel': ['Petrol'], 'body': 'Sedan'},
        'Elevate': {'price': (1160000, 1650000), 'fuel': ['Petrol'], 'body': 'SUV'}
    },
    'Kia': {
        'Seltos': {'price': (1090000, 2050000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'Sonet': {'price': (799000, 1580000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'Carens': {'price': (1050000, 1980000), 'fuel': ['Petrol', 'Diesel'], 'body': 'MUV'}
    },
    'MG': {
        'Hector': {'price': (1400000, 2200000), 'fuel': ['Petrol', 'Diesel'], 'body': 'SUV'},
        'Astor': {'price': (998000, 1800000), 'fuel': ['Petrol'], 'body': 'SUV'},
        'Comet EV': {'price': (699000, 950000), 'fuel': ['Electric'], 'body': 'Hatchback'},
        'ZS EV': {'price': (1900000, 2550000), 'fuel': ['Electric'], 'body': 'SUV'}
    },
    'Skoda': {
        'Slavia': {'price': (1150000, 1880000), 'fuel': ['Petrol'], 'body': 'Sedan'},
        'Kushaq': {'price': (1100000, 2000000), 'fuel': ['Petrol'], 'body': 'SUV'}
    },
    'Volkswagen': {
        'Virtus': {'price': (1150000, 1950000), 'fuel': ['Petrol'], 'body': 'Sedan'},
        'Taigun': {'price': (1170000, 2000000), 'fuel': ['Petrol'], 'body': 'SUV'}
    }
}

transmissions = ['Manual', 'Automatic']
colors = ['Red', 'Blue', 'White', 'Black', 'Silver', 'Grey']
feature_list = ['Sunroof', 'Alloy Wheels', 'Leather Seats', 'Touchscreen', 'Reverse Camera', 'Ventilated Seats', 'ADAS', 'Cruise Control', '360 Camera', '6 Airbags']

data = []

# Generate 5000 cars
for i in range(5000):
    brand = random.choice(list(model_details.keys()))
    model = random.choice(list(model_details[brand].keys()))
    details = model_details[brand][model]
    
    body_type = details['body']
    fuel = random.choice(details['fuel'])
    
    # Real-world price range based on model
    min_p, max_p = details['price']
    price = random.randint(min_p, max_p)
    
    # Year logic
    year = random.randint(2018, 2024)
    
    # Transmission logic (EVs are always automatic)
    if fuel == 'Electric':
        transmission = 'Automatic'
    else:
        # Some models or variants are manual/automatic
        transmission = random.choice(transmissions)
    
    if transmission == 'Automatic' and fuel != 'Electric':
        price += 100000 # Automatic premium
        
    # Depreciation logic if car is older
    years_old = 2024 - year
    if years_old > 0:
        price = price * (0.85 ** years_old) # 15% annual depreciation

    # Round price to nearest 1000
    price = round(price, -3)

    # Engine and Mileage logic
    if fuel == 'Electric':
        engine = 0
        mileage = random.uniform(300, 500) # Range km
    else:
        # Approximate engine sizes based on model/body
        if body_type == 'Hatchback': engine = random.choice([800, 1000, 1200])
        elif body_type == 'Sedan': engine = random.choice([1200, 1500])
        elif body_type == 'SUV': engine = random.choice([1200, 1500, 2000, 2200])
        else: engine = random.choice([1500, 2200])
        
        # Approximate real milage
        base_mileage = { 'Hatchback': 20, 'Sedan': 18, 'SUV': 14, 'MUV': 13 }[body_type]
        if fuel == 'Diesel': base_mileage += 3
        if fuel == 'CNG': base_mileage += 7
        if fuel == 'Hybrid': base_mileage += 9
        
        mileage = base_mileage + random.uniform(-2, 2)
        mileage = round(mileage, 1)

    # Seats
    seats = 5
    if model in ['Safari', 'XUV700', 'Scorpio-N', 'Carens', 'Ertiga', 'Innova Hycross', 'Invicto']:
        seats = random.choice([6, 7])

    # Safety rating (Brand specific tendencies)
    if brand in ['Tata', 'Mahindra', 'Volkswagen', 'Skoda']:
        safety_rating = random.choice([4, 5])
    else:
        safety_rating = random.choice([2, 3, 4, 5])

    features = ", ".join(random.sample(feature_list, random.randint(3, 8)))
    color = random.choice(colors)
    image_url = f"https://source.unsplash.com/800x600/?{brand},{model},car"

    data.append({
        'id': i + 1,
        'car_name': f"{brand} {model}",
        'brand': brand,
        'model': model,
        'year': year,
        'price': int(price),
        'fuel_type': fuel,
        'transmission': transmission,
        'body_type': body_type,
        'mileage': mileage,
        'engine': engine,
        'seats': seats,
        'safety_rating': safety_rating,
        'color': color,
        'features': features,
        'image_url': image_url
    })

df = pd.DataFrame(data)
df.to_csv('cars_dataset.csv', index=False)
print("Updated 'cars_dataset.csv' with 5000 rows of real-world Indian car data.")
