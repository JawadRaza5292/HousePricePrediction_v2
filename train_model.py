# ==========================================
# House Price Prediction System Version 2.0
# Dataset Generator
# ==========================================

import pandas as pd
import random
import os

# Create dataset folder if it doesn't exist
os.makedirs("dataset", exist_ok=True)

# List of Sindh Cities
cities = [
    "Karachi",
    "Hyderabad",
    "Sukkur",
    "Nawabshah",
    "Larkana",
    "Mirpurkhas",
    "Khairpur",
    "Jacobabad"
]

# Property Types
property_types = [
    "House",
    "Apartment",
    "Villa"
]

houses = []

for i in range(400):

    city = random.choice(cities)
    area = random.randint(600, 5000)
    bedrooms = random.randint(1, 8)
    bathrooms = random.randint(1, 6)
    floors = random.randint(1, 3)
    garage = random.randint(0, 1)
    age = random.randint(0, 30)
    furnished = random.randint(0, 1)
    solar = random.randint(0, 1)
    backup = random.randint(0, 1)
    road = random.randint(20, 80)
    distance = round(random.uniform(1, 30), 1)
    school = round(random.uniform(0.2, 10), 1)
    hospital = round(random.uniform(0.5, 12), 1)
    market = round(random.uniform(0.2, 8), 1)
    property_type = random.choice(property_types)

    # Base price
    house_price = area * 7000

    # Bedrooms
    house_price += bedrooms * 500000

    # Bathrooms
    house_price += bathrooms * 300000

    # Garage Bonus
    if garage == 1:
        house_price += 800000

    # Furnished Bonus
    if furnished == 1:
        house_price += 1000000

    # Solar Bonus
    if solar == 1:
        house_price += 1200000

    # Electricity Backup Bonus
    if backup == 1:
        house_price += 500000

    # Property Type Bonus
    if property_type == "Villa":
        house_price += 3000000
    elif property_type == "House":
        house_price += 1500000

    # City Bonus
    city_bonus = {
        "Karachi": 5000000,
        "Hyderabad": 3000000,
        "Sukkur": 2000000,
        "Nawabshah": 1800000,
        "Larkana": 1700000,
        "Mirpurkhas": 1600000,
        "Khairpur": 1500000,
        "Jacobabad": 1400000
    }

    house_price += city_bonus[city]

    # Age Deduction
    house_price -= age * 50000

    house = {
        "House_ID": f"H{i+1:04}",
        "City": city,
        "Area_sqft": area,
        "Bedrooms": bedrooms,
        "Bathrooms": bathrooms,
        "Floors": floors,
        "Garage": garage,
        "Age": age,
        "Furnished": furnished,
        "Solar_System": solar,
        "Electricity_Backup": backup,
        "Road_Width": road,
        "Distance_City": distance,
        "Nearby_School": school,
        "Nearby_Hospital": hospital,
        "Nearby_Market": market,
        "Property_Type": property_type,
        "House_Price": house_price
    }

    houses.append(house)

df = pd.DataFrame(houses)

print("=" * 60)
print("House Price Prediction System Version 2.0")
print("=" * 60)

print("\nFirst 5 Records:\n")
print(df.head())

print("\nDataset Shape:")
print(df.shape)

df.to_csv("dataset/house_data_pakistan.csv", index=False)

print("\n===================================")
print("Dataset Saved Successfully!")
print("Location: dataset/house_data_pakistan.csv")
print("===================================")