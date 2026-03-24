"""
Generate sample B2C test data matching the schema template fields.
Creates a CSV file with 50 realistic test records.
"""

import csv
import random
import string
from datetime import datetime, timedelta

random.seed(42)

FIRST_NAMES = ["James", "Maria", "Rahul", "Priya", "John", "Emma", "Carlos", "Fatima",
               "Wei", "Aisha", "Michael", "Sofia", "Arjun", "Olivia", "David",
               "Liam", "Ananya", "Lucas", "Isabella", "Ahmed"]

LAST_NAMES = ["Smith", "Johnson", "Patel", "Garcia", "Brown", "Wilson", "Kumar",
              "Martinez", "Chen", "Ali", "Davis", "Miller", "Sharma", "Lopez",
              "Lee", "Taylor", "Singh", "Anderson", "Thomas", "Moore"]

CITIES = {
    "US": [("New York", "NY", "10001"), ("Los Angeles", "CA", "90001"),
           ("Chicago", "IL", "60601"), ("Houston", "TX", "77001")],
    "IN": [("Mumbai", "MH", "400001"), ("Delhi", "DL", "110001"),
           ("Bangalore", "KA", "560001"), ("Chennai", "TN", "600001")],
    "UK": [("London", "ENG", "EC1A 1BB"), ("Manchester", "ENG", "M1 1AA"),
           ("Birmingham", "ENG", "B1 1AA"), ("Leeds", "ENG", "LS1 1AA")],
    "BR": [("Sao Paulo", "SP", "01000-000"), ("Rio de Janeiro", "RJ", "20000-000"),
           ("Brasilia", "DF", "70000-000"), ("Salvador", "BA", "40000-000")],
}

STREETS = ["123 Main St", "456 Oak Ave", "789 Park Blvd", "321 Elm Dr",
           "555 River Rd", "100 Lake View", "42 Hill Crest", "77 Sunset Ln"]

TIERS = ["Bronze", "Silver", "Gold", "Platinum"]
CATEGORIES = ["Men's Clothing", "Women's Clothing", "Footwear", "Accessories",
              "Sportswear", "Kids", "Ethnic Wear", "Winter Collection"]
CHANNELS = ["Email", "SMS", "Push", "WhatsApp"]
DEVICES = ["Mobile", "Desktop", "Tablet"]
GENDERS = ["Male", "Female", "Non-Binary", "Prefer not to say"]


def random_date(start_year=2020, end_year=2025):
    start = datetime(start_year, 1, 1)
    end = datetime(end_year, 12, 31)
    delta = end - start
    rand_days = random.randint(0, delta.days)
    return (start + timedelta(days=rand_days)).strftime("%Y-%m-%d")


def random_datetime(start_year=2023, end_year=2025):
    d = random_date(start_year, end_year)
    h, m, s = random.randint(0, 23), random.randint(0, 59), random.randint(0, 59)
    return f"{d}T{h:02d}:{m:02d}:{s:02d}Z"


def random_email(first, last):
    domains = ["gmail.com", "yahoo.com", "outlook.com", "hotmail.com", "company.com"]
    return f"{first.lower()}.{last.lower()}{random.randint(1,99)}@{random.choice(domains)}"


def random_phone(country):
    if country == "US": return f"+1{random.randint(2000000000, 9999999999)}"
    if country == "IN": return f"+91{random.randint(7000000000, 9999999999)}"
    if country == "UK": return f"+44{random.randint(7000000000, 7999999999)}"
    return f"+55{random.randint(11900000000, 99999999999)}"


def generate_sample_data(num_records=50):
    rows = []
    countries = list(CITIES.keys())

    for i in range(num_records):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        country = random.choice(countries)
        city, state, postal = random.choice(CITIES[country])
        tier_idx = random.randint(0, 3)

        row = {
            "B2C.firstName":          first,
            "B2C.lastName":           last,
            "B2C.emailAddress":       random_email(first, last),
            "B2C.phoneNumber":        random_phone(country),
            "B2C.dateOfBirth":        random_date(1965, 2004),
            "B2C.gender":             random.choice(GENDERS),
            "B2C.address.street":     random.choice(STREETS),
            "B2C.address.city":       city,
            "B2C.address.state":      state,
            "B2C.address.postalCode": postal,
            "B2C.address.country":    country,
            "B2C.loyaltyId":          f"LYL-{random.randint(100000, 999999)}",
            "B2C.loyaltyTier":        TIERS[tier_idx],
            "B2C.loyaltyPoints":      random.randint(100, 50000),
            "B2C.accountCreationDate": random_datetime(2020, 2024),
            "B2C.lastPurchaseDate":   random_datetime(2024, 2025),
            "B2C.totalSpend":         round(random.uniform(50, 25000), 2),
            "B2C.totalOrders":        random.randint(1, 150),
            "B2C.preferredCategory":  random.choice(CATEGORIES),
            "B2C.averageOrderValue":  round(random.uniform(20, 500), 2),
            "B2C.emailOptIn":         random.choice(["true", "false"]),
            "B2C.smsOptIn":           random.choice(["true", "false"]),
            "B2C.preferredChannel":   random.choice(CHANNELS),
            "B2C.lastLoginDate":      random_datetime(2025, 2025),
            "B2C.deviceType":         random.choice(DEVICES),
        }
        rows.append(row)

    # Write CSV
    output = "sample_test_data.csv"
    fieldnames = list(rows[0].keys())
    with open(output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"[OK] Generated {num_records} records -> {output}")


if __name__ == "__main__":
    generate_sample_data(50)
