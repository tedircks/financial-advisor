import requests
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from ..config import FMP_API_KEY

class FMPService:
    BASE_URL = "https://financialmodelingprep.com/api/v3"
    
    def __init__(self):
        if not FMP_API_KEY:
            raise ValueError("FMP_API_KEY environment variable is not set")
        self.api_key = FMP_API_KEY

    def _get(self, endpoint: str, params: Dict = {}) -> Optional[Dict]:
        """Helper to make GET requests to FMP"""
        url = f"{self.BASE_URL}/{endpoint}"
        # Always add API key
        if "?" in url:
            url += f"&apikey={self.api_key}"
        else:
            url += f"?apikey={self.api_key}"
            
        # Add other params
        for k, v in params.items():
            url += f"&{k}={v}"
            
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            if not data:
                return None
            return data
        except Exception as e:
            print(f"Error fetching {endpoint}: {e}")
            return None

    def get_company_profile(self, ticker: str) -> Dict:
        """Get company profile (Business summary, sector, CEO, etc)"""
        data = self._get(f"profile/{ticker}")
        if data and isinstance(data, list):
            return data[0]
        return {}

    def get_key_metrics(self, ticker: str) -> Dict:
        """Get key metrics (PE, PB, Debt/Equity, etc)"""
        data = self._get(f"key-metrics-ttm/{ticker}")
        if data and isinstance(data, list):
            return data[0]
        return {}

    def get_financial_growth(self, ticker: str) -> Dict:
        """Get financial growth metrics"""
        data = self._get(f"financial-growth/{ticker}", {"period": "annual", "limit": 1})
        if data and isinstance(data, list):
            return data[0]
        return {}
        
    def get_insider_trades(self, ticker: str) -> List[Dict]:
        """Get recent insider trading activity"""
        data = self._get(f"insider-trading/{ticker}", {"limit": 10})
        if data and isinstance(data, list):
            return data
        return []
        
    def get_stock_news(self, ticker: str) -> List[Dict]:
        """Get recent news for a stock"""
        data = self._get(f"stock_news", {"tickers": ticker, "limit": 5})
        if data and isinstance(data, list):
            return data
        return []
        
    def get_analyst_ratings(self, ticker: str) -> List[Dict]:
        """Get analyst ratings"""
        data = self._get(f"analyst-stock-recommendations/{ticker}", {"limit": 1})
        if data and isinstance(data, list):
            return data
        return []

    def get_full_dossier(self, ticker: str) -> Dict:
        """Aggregate all data into a comprehensive dossier for the agent"""
        return {
            "profile": self.get_company_profile(ticker),
            "metrics": self.get_key_metrics(ticker),
            "growth": self.get_financial_growth(ticker),
            "insider_trades": self.get_insider_trades(ticker),
            "news": self.get_stock_news(ticker),
            "analyst_ratings": self.get_analyst_ratings(ticker)
        }
