import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME")

if not GEMINI_API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is not set. Please add it to your .env file."
    )

client = genai.Client(api_key=GEMINI_API_KEY)



# Tool 1: Flight booking schedule

# mock database of known routes so results are deterministic.
_FLIGHT_ROUTES = {
    ("lagos", "nairobi"): {
        "outbound_duration_hours": 5.5,
        "return_duration_hours": 5.75,
        "round_trip_price_usd": 480.00,
        "airline": "Kenya Airways",
    },
}

_DEFAULT_FLIGHT = {
    "outbound_duration_hours": 4.0,
    "return_duration_hours": 4.0,
    "round_trip_price_usd": 400.00,
    "airline": "Generic Airlines",
}


def get_flight_booking_schedule(origin: str, destination: str) -> dict:
    """Returns the round-trip flight schedule and pricing (in USD) between two cities.

    Args:
        origin: The city the traveler is departing from (e.g. "Lagos").
        destination: The city the traveler is flying to (e.g. "Nairobi").

    Returns:
        A dictionary containing:
            origin: the origin city
            destination: the destination city
            airline: the operating airline
            outbound_duration_hours: flight duration in hours from origin to destination
            return_duration_hours: flight duration in hours from destination back to origin
            total_duration_hours: combined round-trip flight duration in hours
            round_trip_price_usd: total round-trip ticket price in USD
    """
    key = (origin.strip().lower(), destination.strip().lower())
    data = _FLIGHT_ROUTES.get(key, _DEFAULT_FLIGHT)
    total_duration = data["outbound_duration_hours"] + data["return_duration_hours"]
    return {
        "origin": origin,
        "destination": destination,
        "airline": data["airline"],
        "outbound_duration_hours": data["outbound_duration_hours"],
        "return_duration_hours": data["return_duration_hours"],
        "total_duration_hours": total_duration,
        "round_trip_price_usd": data["round_trip_price_usd"],
    }



# Tool 2: Hotel booking schedule
_HOTEL_RATES = {
    "nairobi": 135.00,
}

_DEFAULT_HOTEL_RATE = 100.00


def get_hotel_booking_schedule(city: str, nights: int) -> dict:
    """Returns the hotel booking schedule and pricing (in USD) for a stay in a given city.

    Args:
        city: The city where the hotel is booked (e.g. "Nairobi").
        nights: The number of nights the traveler will stay.

    Returns:
        A dictionary containing:
            city: the city of the hotel stay
            nights: number of nights booked
            price_per_night_usd: nightly rate in USD
            total_price_usd: total hotel cost in USD (price_per_night_usd * nights)
    """
    rate = _HOTEL_RATES.get(city.strip().lower(), _DEFAULT_HOTEL_RATE)
    total = round(rate * nights, 2)
    return {
        "city": city,
        "nights": nights,
        "price_per_night_usd": rate,
        "total_price_usd": total,
    }



# Tool 3: Currency conversion

_FIXED_RATES_TO_USD = {
    "USD": 1.0,
    "NGN": 1 / 1550.0,
    "EUR": 1 / 0.92,
    "GBP": 1 / 0.79,
    "KES": 1 / 129.0,
}


def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """Converts a monetary amount from one currency to another using fixed exchange rates.

    Args:
        amount: The numeric amount to convert.
        from_currency: The 3-letter currency code the amount is currently in (e.g. "USD").
        to_currency: The 3-letter currency code to convert the amount into (e.g. "NGN").

    Returns:
        A dictionary containing:
            amount: the original amount
            from_currency: the original currency code
            to_currency: the target currency code
            rate: the exchange rate applied
            converted_amount: the resulting amount in the target currency
    """
    from_code = from_currency.strip().upper()
    to_code = to_currency.strip().upper()

    if from_code == to_code:
        rate = 1.0
    else:
        from_to_usd = _FIXED_RATES_TO_USD.get(from_code, 1.0)
        to_to_usd = _FIXED_RATES_TO_USD.get(to_code, 1.0)
        # amount * from_to_usd = amount in USD; divide by to_to_usd to get target currency
        rate = from_to_usd / to_to_usd

    converted = round(amount * rate, 2)
    return {
        "amount": amount,
        "from_currency": from_code,
        "to_currency": to_code,
        "rate": rate,
        "converted_amount": converted,
    }


def main():
    prompt = (
        "I'm taking a flight from Lagos to Nairobi for a conference. I would "
        "like to know the total flight time back and forth, and the total "
        "cost of logistics for this conference if I'm staying for three days."
    )

    response = client.models.generate_content(
        model=LLM_MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            tools=[
                get_flight_booking_schedule,
                get_hotel_booking_schedule,
                convert_currency,
            ],
        ),
    )

    print(response.text)


if __name__ == "__main__":
    main()