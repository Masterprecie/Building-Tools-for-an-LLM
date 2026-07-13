# Conference Logistics Assistant

A natural-language conference logistics assistant powered by the Gemini GenAI SDK (`google-genai`) with automatic function calling.

Given a prompt like "flight from Lagos to Nairobi, staying 3 days", the model calls local tools to compute flight time and total trip cost.

## Tools

1. `get_flight_booking_schedule` - round-trip flight duration & price (USD)
2. `get_hotel_booking_schedule` - hotel price for a given number of nights (USD)
3. `convert_currency` - convert an amount between currencies

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file with:

```
GEMINI_API_KEY=your_api_key_here
LLM_MODEL_NAME=gemini-2.0-flash
```

## Run

```bash
python main.py
```
