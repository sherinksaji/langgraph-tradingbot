import os
from dotenv import load_dotenv
from alpaca.trading.client import TradingClient
from alpaca.data.historical import StockHistoricalDataClient

# Load .env file into environment variables
load_dotenv()


def get_trading_client() -> TradingClient:
    key = os.environ["ALPACA_API_KEY"]
    secret = os.environ["ALPACA_API_SECRET"]
    paper = os.environ.get("ALPACA_PAPER", "true").lower() == "true"

    return TradingClient(api_key=key, secret_key=secret, paper=paper)


def get_data_client() -> StockHistoricalDataClient:
    key = os.environ["ALPACA_API_KEY"]
    secret = os.environ["ALPACA_API_SECRET"]

    return StockHistoricalDataClient(api_key=key, secret_key=secret)
