import pandas as pd

# Fictional HR Management hotel properties across EMEA
hotels = [
    ["AH001", "HR Management London Central", "London", "United Kingdom", "Europe"],
    ["AH002", "HR Management Manchester", "Manchester", "United Kingdom", "Europe"],
    ["AH003", "HR Management Edinburgh", "Edinburgh", "United Kingdom", "Europe"],
    ["AH004", "HR Management Paris", "Paris", "France", "Europe"],
    ["AH005", "HR Management Berlin", "Berlin", "Germany", "Europe"],
    ["AH006", "HR Management Amsterdam", "Amsterdam", "Netherlands", "Europe"],
    ["AH007", "HR Management Madrid", "Madrid", "Spain", "Europe"],
    ["AH008", "HR Management Rome", "Rome", "Italy", "Europe"],
    ["AH009", "HR Management Dubai Marina", "Dubai", "United Arab Emirates", "Middle East"],
    ["AH010", "HR Management Abu Dhabi", "Abu Dhabi", "United Arab Emirates", "Middle East"],
    ["AH011", "HR Management Doha", "Doha", "Qatar", "Middle East"],
    ["AH012", "HR Management Riyadh", "Riyadh", "Saudi Arabia", "Middle East"],
    ["AH013", "HR Management Cairo", "Cairo", "Egypt", "Africa"],
    ["AH014", "HR Management Cape Town", "Cape Town", "South Africa", "Africa"],
    ["AH015", "HR Management Nairobi", "Nairobi", "Kenya", "Africa"]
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