
from predict import predict_rent

property_data = {
    "BHK": 2,
    "Size": 1100,
    "Bathroom": 2,
    "City": "Kolkata",
    "Furnishing Status": "Unfurnished",
    "Area Type": "Super Area",
    "Tenant Preferred": "Bachelors/Family"
}

predicted_rent = predict_rent(property_data)

print("\nSTAYFINDER RENT PREDICTION")
print("--------------------------")
print(f"Predicted Monthly Rent: ₹{predicted_rent:,}")
