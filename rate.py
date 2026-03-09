import requests
import json
import os
from datetime import datetime

import psycopg2

def fetch_usd_exchange_rate():
    """
    Fetch USD exchange rate from BCV API (Banco Central de Venezuela).
    Returns:
        tuple: (rate, date) with rate as float (8 decimal precision) and date as string
               (e.g. "2026-03-07"), or None if failed
    """
    try:
        response = requests.get(
            'https://bcv-api.rafnixg.dev/rates/',
            timeout=30
        )
        response.raise_for_status()
        data = response.json()
        exchange_rate = round(float(data['dollar']), 8)
        rate_date = data.get('date', '')
        return (exchange_rate, rate_date)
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


def record_to_database(rate, date):
    """
    Insert (rate, date) into PostgreSQL darfa.exch_rate.
    Uses ON CONFLICT to update if the date already exists.
    """
    try:
        if os.environ.get('DATABASE_URL'):
            conn = psycopg2.connect(os.environ['DATABASE_URL'])
        else:
            conn = psycopg2.connect(
                dbname=os.environ.get('PGDATABASE', 'darfa'),
                user=os.environ.get('PGUSER', 'postgres'),
                password=os.environ.get('PGPASSWORD', ''),
                host=os.environ.get('PGHOST', 'localhost'),
                port=os.environ.get('PGPORT', '5432'),
            )
        with conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO exch_rate (rate, date)
                    VALUES (%s, %s::date)
                    ON CONFLICT (date) DO UPDATE SET rate = EXCLUDED.rate
                    """,
                    (rate, date)
                )
        print(f"Rate {rate} for {date} recorded in database")
    except psycopg2.Error as e:
        print(f"Database error recording exchange rate: {e}")
    except Exception as e:
        print(f"Unexpected error recording to database: {e}")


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

    if day_of_week in (5, 6):  # Saturday or Sunday
        return load_friday_rate()

    # Monday-Friday: fetch from API, record to DB, save to JSON on Friday
    result = fetch_usd_exchange_rate()
    if result is not None:
        rate, date = result
        record_to_database(rate, date)
        if day_of_week == 4:  # Friday
            save_friday_rate(rate)
        return rate
    return None

if __name__ == "__main__":
    rate = get_exchange_rate_for_day()
    print(f"USD exchange rate: {rate}")