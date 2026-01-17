"""
ETF Service - Fetches and caches ETF holdings and sector data from FMP API
"""
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
from sqlalchemy.orm import Session

from ..config import FMP_API_KEY
from ..database import ETFHolding, ETFSectorWeight, Holding

FMP_BASE_URL = "https://financialmodelingprep.com/stable"
CACHE_DAYS = 7  # Consider data stale after 7 days


class ETFService:
    def __init__(self, session: Session):
        self.session = session
        
    def _is_etf(self, ticker: str) -> bool:
        """Check if a ticker is likely an ETF based on common patterns"""
        # Common ETF tickers in the portfolio
        known_etfs = {
            'VTI', 'VUG', 'VIG', 'VBK', 'VBR', 'VWO', 'VYM', 'VXUS',
            'EFA', 'DVY', 'IBIT', 'SPY', 'QQQ', 'IWM', 'DIA', 'VOO',
            'VEA', 'VGT', 'VHT', 'VNQ', 'BND', 'AGG', 'TLT', 'GLD'
        }
        return ticker.upper() in known_etfs
    
    def get_portfolio_etfs(self, portfolio_id: int) -> List[str]:
        """Get list of ETF tickers in a portfolio"""
        holdings = self.session.query(Holding).filter(
            Holding.portfolio_id == portfolio_id
        ).all()
        
        etf_tickers = set()
        for h in holdings:
            if h.ticker and self._is_etf(h.ticker):
                etf_tickers.add(h.ticker.upper())
        
        return list(etf_tickers)
    
    def needs_refresh(self, etf_ticker: str) -> bool:
        """Check if ETF data needs to be refreshed (>7 days old or missing)"""
        holding = self.session.query(ETFHolding).filter(
            ETFHolding.etf_ticker == etf_ticker.upper()
        ).first()
        
        if not holding:
            return True
            
        age = datetime.utcnow() - holding.last_updated
        return age > timedelta(days=CACHE_DAYS)
    
    def get_stale_etfs(self, portfolio_id: int) -> List[Dict[str, Any]]:
        """Get list of ETFs that need refresh with their age info"""
        etfs = self.get_portfolio_etfs(portfolio_id)
        stale = []
        
        for ticker in etfs:
            holding = self.session.query(ETFHolding).filter(
                ETFHolding.etf_ticker == ticker
            ).first()
            
            if not holding:
                stale.append({
                    "ticker": ticker,
                    "status": "never_fetched",
                    "days_old": None
                })
            else:
                age = datetime.utcnow() - holding.last_updated
                if age > timedelta(days=CACHE_DAYS):
                    stale.append({
                        "ticker": ticker,
                        "status": "stale",
                        "days_old": age.days
                    })
        
        return stale
    
    def fetch_etf_holdings(self, etf_ticker: str) -> bool:
        """Fetch ETF holdings from FMP API and cache them"""
        if not FMP_API_KEY:
            print("ERROR: FMP_API_KEY not configured")
            return False
            
        ticker = etf_ticker.upper()
        url = f"{FMP_BASE_URL}/etf/holdings"
        params = {"symbol": ticker, "apikey": FMP_API_KEY}
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if not data:
                print(f"No holdings data returned for {ticker}")
                return False
            
            # Clear old holdings for this ETF
            self.session.query(ETFHolding).filter(
                ETFHolding.etf_ticker == ticker
            ).delete()
            
            # Insert new holdings
            now = datetime.utcnow()
            for item in data:
                # FMP returns weight as percentage (e.g., 6.8), convert to decimal
                weight = item.get("weightPercentage", 0) or 0
                if weight > 1:
                    weight = weight / 100
                    
                holding = ETFHolding(
                    etf_ticker=ticker,
                    holding_ticker=item.get("asset", ""),
                    holding_name=item.get("name", ""),
                    weight=weight,
                    last_updated=now
                )
                self.session.add(holding)
            
            self.session.commit()
            print(f"Cached {len(data)} holdings for {ticker}")
            return True
            
        except requests.RequestException as e:
            print(f"Error fetching holdings for {ticker}: {e}")
            return False
    
    def fetch_sector_weights(self, etf_ticker: str) -> bool:
        """Fetch ETF sector weights from FMP API and cache them"""
        if not FMP_API_KEY:
            print("ERROR: FMP_API_KEY not configured")
            return False
            
        ticker = etf_ticker.upper()
        url = f"{FMP_BASE_URL}/etf/sector-weightings"
        params = {"symbol": ticker, "apikey": FMP_API_KEY}
        
        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if not data:
                print(f"No sector data returned for {ticker}")
                return False
            
            # Clear old sector weights for this ETF
            self.session.query(ETFSectorWeight).filter(
                ETFSectorWeight.etf_ticker == ticker
            ).delete()
            
            # Insert new sector weights
            now = datetime.utcnow()
            for item in data:
                # FMP returns weight as percentage string (e.g., "28.5%")
                weight_str = item.get("weightPercentage", "0")
                if isinstance(weight_str, str):
                    weight = float(weight_str.replace("%", "")) / 100
                else:
                    weight = float(weight_str)
                    if weight > 1:
                        weight = weight / 100
                    
                sector_weight = ETFSectorWeight(
                    etf_ticker=ticker,
                    sector=item.get("sector", "Unknown"),
                    weight=weight,
                    last_updated=now
                )
                self.session.add(sector_weight)
            
            self.session.commit()
            print(f"Cached {len(data)} sector weights for {ticker}")
            return True
            
        except requests.RequestException as e:
            print(f"Error fetching sector weights for {ticker}: {e}")
            return False
    
    def refresh_etf(self, etf_ticker: str) -> Dict[str, bool]:
        """Refresh both holdings and sector data for an ETF"""
        holdings_ok = self.fetch_etf_holdings(etf_ticker)
        sectors_ok = self.fetch_sector_weights(etf_ticker)
        
        return {
            "ticker": etf_ticker,
            "holdings_refreshed": holdings_ok,
            "sectors_refreshed": sectors_ok
        }
    
    def refresh_portfolio_etfs(self, portfolio_id: int, force: bool = False) -> List[Dict]:
        """Refresh all ETFs in a portfolio that need updating"""
        if force:
            etfs = self.get_portfolio_etfs(portfolio_id)
        else:
            stale = self.get_stale_etfs(portfolio_id)
            etfs = [e["ticker"] for e in stale]
        
        results = []
        for ticker in etfs:
            result = self.refresh_etf(ticker)
            results.append(result)
        
        return results
    
    def get_cached_holdings(self, etf_ticker: str) -> List[ETFHolding]:
        """Get cached holdings for an ETF"""
        return self.session.query(ETFHolding).filter(
            ETFHolding.etf_ticker == etf_ticker.upper()
        ).all()
    
    def get_cached_sector_weights(self, etf_ticker: str) -> List[ETFSectorWeight]:
        """Get cached sector weights for an ETF"""
        return self.session.query(ETFSectorWeight).filter(
            ETFSectorWeight.etf_ticker == etf_ticker.upper()
        ).all()
