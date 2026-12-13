SCHEMA_VERSION = "shipment-v1"

# Keys are the canonical mapping input names. Values are suggestions, not semantic defaults.
ALIASES = {
    "shipment_id": ("ShipmentID", "Shipment ID", "Load ID", "Freight Shipment ID"),
    "shipment_date": ("Date", "Date_ship", "Ship Date", "Pickup Date"),
    "customer_reference": ("Customer Reference", "Reference"),
    "origin_city": ("OriginCity", "Ship From City"),
    "origin_region": ("Origin State", "OriginState", "Origin Province"),
    "origin_postal": ("Origin Postal Code", "Origin Zip"),
    "origin_country": ("Origin Country",),
    "destination_city": ("DestinationCity", "Ship To City"),
    "destination_region": ("Destination State", "DestinationState", "Destination Province"),
    "destination_postal": ("Destination Postal Code", "Destination Zip"),
    "destination_country": ("Destination Country",),
    "carrier": ("CarrierName", "Carrier Name", "Transport Provider"),
    "mode": ("Mode", "Transport Mode", "Shipment Mode"),
    "distance": ("Distance_Miles", "Distance_KM", "Mileage", "Miles"),
    "distance_unit": ("Distance Unit",),
    "weight": ("LoadWeight_lbs", "Weight_kg", "Load Weight"),
    "weight_unit": ("Weight Unit",),
    "volume": ("Load Volume", "Cubic Volume"),
    "volume_unit": ("Volume Unit",),
    "pallet_count": ("Pallets", "Pallet Count"),
    "load_type": ("Load Type", "Equipment Type"),
    "commodity": ("Commodity", "Commodity Type"),
    "reported_freight_cost": (
        "Total Freight Cost",
        "FreightCost_USD",
        "Freight Cost",
        "Actual Charge",
    ),
    "base_freight_cost": ("Base Freight", "Base Charge", "Linehaul Charge"),
    "fuel_surcharge": ("Fuel Surcharge", "FuelCost_USD", "FSC"),
    "carrier_fuel_expense": ("Carrier Fuel Expenditure", "FuelCost_USD"),
    "accessorial_cost": ("AccessorialCharges", "Accessorial Cost"),
    "other_surcharge": ("Other Surcharges",),
    "currency": ("Currency", "Currency Code"),
    "rate_type": ("Rate Type",),
    "contract_rate": ("Contract Rate", "Agreed Rate"),
    "contract_rate_basis": ("Contract Rate Basis", "Rate Basis"),
    "planned_delivery_date": ("Planned Delivery Date", "Promised Delivery Date"),
    "actual_delivery_date": ("Actual Delivery Date", "Delivered Date"),
    "planned_delivery_at": ("Planned Delivery Timestamp", "Promised Delivery Timestamp"),
    "actual_delivery_at": ("Actual Delivery Timestamp", "Delivered Timestamp"),
    "planned_delivery_hours": ("PlannedDelivery_hrs", "Planned Delivery Hours"),
    "actual_delivery_hours": ("DeliveryTime_hrs", "Actual Delivery Hours"),
    "delivery_status": ("DeliveryStatus", "Shipment Status"),
    "invoice_date": ("Invoice Date",),
    "payment_date": ("Payment Date",),
}

REQUIRED = ("shipment_id", "shipment_date", "origin_city", "destination_city")
MONEY_FIELDS = (
    "reported_freight_cost",
    "base_freight_cost",
    "fuel_surcharge",
    "carrier_fuel_expense",
    "accessorial_cost",
    "other_surcharge",
    "contract_rate",
)
COMPONENTS = ("fuel_surcharge", "accessorial_cost", "other_surcharge")
CURRENCIES = ("USD", "CAD", "EUR", "GBP", "MXN", "AUD", "NZD", "CHF", "JPY", "CNY", "INR")
MODES = {
    "truckload": "truckload",
    "tl": "truckload",
    "ftl": "truckload",
    "ltl": "ltl",
    "less than truckload": "ltl",
    "parcel": "parcel",
    "air": "air",
    "ocean": "ocean",
    "rail": "rail",
    "intermodal": "intermodal",
    "truck": "road_other",
    "road": "road_other",
    "road_other": "road_other",
}
RATE_BASES = ("per_shipment", "per_mile", "per_km", "per_lb", "per_kg")
DISTANCE_FACTORS = {"mi": "1", "mile": "1", "miles": "1", "km": "0.621371192237334"}
WEIGHT_FACTORS = {"lb": "1", "lbs": "1", "pound": "1", "kg": "2.204622621848776"}
VOLUME_FACTORS = {"ft3": "1", "cu ft": "1", "m3": "35.31466672148859"}
DELIVERY_STATUS = {
    "delivered": "delivered",
    "completed": "delivered",
    "in transit": "in_transit",
    "pending": "pending",
    "cancelled": "cancelled",
    "canceled": "cancelled",
    "failed": "failed",
    "returned": "returned",
    "unknown": "unknown",
}
