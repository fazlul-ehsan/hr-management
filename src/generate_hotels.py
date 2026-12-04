import pandas as pd

# Fictional HR Management hotel properties across EMEA
hotels = [
    ["HM001", "HR Management London Central", "London", "United Kingdom", "Europe"],
    ["HM002", "HR Management Manchester", "Manchester", "United Kingdom", "Europe"],
    ["HM003", "HR Management Edinburgh", "Edinburgh", "United Kingdom", "Europe"],
    ["HM004", "HR Management Paris", "Paris", "France", "Europe"],
    ["HM005", "HR Management Berlin", "Berlin", "Germany", "Europe"],
    ["HM006", "HR Management Amsterdam", "Amsterdam", "Netherlands", "Europe"],
    ["HM007", "HR Management Madrid", "Madrid", "Spain", "Europe"],
    ["HM008", "HR Management Rome", "Rome", "Italy", "Europe"],
    ["HM009", "HR Management Dubai Marina", "Dubai", "United Arab Emirates", "Middle East"],
    ["HM010", "HR Management Abu Dhabi", "Abu Dhabi", "United Arab Emirates", "Middle East"],
    ["HM011", "HR Management Doha", "Doha", "Qatar", "Middle East"],
    ["HM012", "HR Management Riyadh", "Riyadh", "Saudi Arabia", "Middle East"],
    ["HM013", "HR Management Cairo", "Cairo", "Egypt", "Africa"],
    ["HM014", "HR Management Cape Town", "Cape Town", "South Africa", "Africa"],
    ["HM015", "HR Management Nairobi", "Nairobi", "Kenya", "Africa"]
]

# Convert the list into a DataFrame
hotels = pd.DataFrame(
    hotels,
    columns=["HotelID", "HotelName", "City", "Country", "Region"]
)

# Save the hotel master data
hotels.to_csv("data/processed/hotels.csv", index=False)

print(hotels)
print(f"\nCreated {len(hotels)} HR Management properties.")