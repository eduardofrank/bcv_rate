import requests
import json
import os
from datetime import datetime

def fetch_usd_exchange_rate():
    """
    Fetch USD exchange rate from BCV API (Banco Central de Venezuela).
    Returns:
        float: USD exchange rate with 8 decimal precision, or None if failed
    """
    try:
        response = requests.get(
            'https://bcv-api.rafnixg.dev/rates/',
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        exchange_rate = round(float(data['dollar']), 8)
        return exchange_rate
    except requests.RequestException as e:
        print(f"Network error fetching exchange rate: {e}")
        return None
    except (ValueError, KeyError) as e:
        print(f"Error parsing exchange rate response: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error fetching exchange rate: {e}")
        return None

def save_friday_rate(rate):
    """Save Friday's exchange rate to a file for weekend use."""
    with open('friday_rate.json', 'w') as f:
        json.dump({'rate': rate}, f)
    print(f"Friday's rate saved: {rate}")

def load_friday_rate():
    """Load Friday's saved exchange rate."""
    try:
        with open('friday_rate.json', 'r') as f:
            data = json.load(f)
            rate = data.get('rate')
            print(f"Using Friday's saved rate: {rate}")
            return rate
    except FileNotFoundError:
        print("Friday's rate file not found. Please run on Friday first.")
        return None

def get_exchange_rate_for_day():
    """Get exchange rate based on the current day of the week."""
    today = datetime.now()
    day_of_week = today.weekday()  # 0=Monday, 4=Friday, 5=Saturday, 6=Sunday
    
    if day_of_week == 4:  # Friday
        rate = fetch_usd_exchange_rate()
        if rate is not None:
            save_friday_rate(rate)
        return rate
    elif day_of_week in (5, 6):  # Saturday or Sunday
        return load_friday_rate()
    else:  # Monday-Thursday
        return fetch_usd_exchange_rate()

if __name__ == "__main__":
    rate = get_exchange_rate_for_day()
    print(f"USD exchange rate: {rate}")