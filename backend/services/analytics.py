import pandas as pd
import numpy as np
from sqlalchemy.orm import Session
from typing import Dict, List, Any
from ..database import Portfolio, Holding
from datetime import datetime, timedelta

class AnalyticsService:
    def __init__(self, session: Session):
        self.session = session

    def get_portfolio_analytics(self, portfolio_id: int, account: str = None) -> Dict[str, Any]:
        """
        Orchestrates the calculation of all portfolio metrics.
        Optionally filters by account name.
        """
        portfolio = self.session.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
        if not portfolio:
            return {"error": "Portfolio not found"}

        holdings = portfolio.holdings
        
        # Filter by account if specified
        if account and account != 'All':
            holdings = [h for h in holdings if h.account_name == account]
        
        if not holdings:
            return {"error": "Portfolio has no holdings"}

        # Convert simple holdings list to a more usable format (DataFrame)
        df = self._holdings_to_df(holdings)

        analytics = {}
        
        # 1. Composition
        analytics['allocation'] = self.calculate_allocation(df)
        
        # 2. Concentration (with ticker aggregation)
        analytics['concentration'] = self.calculate_concentration(df)
        
        # 3. Risk (Beta) - Placeholder until yfinance compat is resolved
        analytics['risk_metrics'] = self.calculate_beta(df)

        return analytics

    def _classify_asset_type(self, ticker: str, description: str = '') -> str:
        """
        Smart classification of asset type based on ticker symbol.
        Only money market funds (SPAXX, FDRXX, etc.) are classified as Cash.
        """
        ticker_upper = ticker.upper() if ticker else ''
        
        # Money market / cash equivalents
        cash_tickers = ['SPAXX', 'SPAXX**', 'FDRXX', 'FDRXX**', 'VMFXX', 'SWVXX']
        if any(cash in ticker_upper for cash in cash_tickers):
            return 'Cash'
        
        # Could add more classifications here in the future
        # e.g., bond ETFs, international, etc.
        
        return 'Equity'

    def _holdings_to_df(self, holdings: List[Holding]) -> pd.DataFrame:
        data = []
        total_value = 0.0
        for h in holdings:
            # Prefer current_value if available, else calc
            val = h.current_value
            if not val or val == 0:
                val = h.quantity * h.current_price
            
            total_value += val
            
            # Use smart classification instead of trusting CSV data
            asset_type = self._classify_asset_type(h.ticker, h.description or '')
            
            data.append({
                'ticker': h.ticker,
                'sector': h.sector or 'Unknown',
                'asset_type': asset_type,
                'value': val,
                'weight': 0.0 # Will calc
            })
            
        df = pd.DataFrame(data)
        if total_value > 0:
            df['weight'] = df['value'] / total_value
        else:
            df['weight'] = 0
            
        return df

    def calculate_allocation(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Returns breakdown by Sector and Asset Type.
        """
        sector_alloc = df.groupby('sector')['weight'].sum().to_dict()
        asset_alloc = df.groupby('asset_type')['weight'].sum().to_dict()
        
        return {
            "sector": sector_alloc,
            "asset_class": asset_alloc
        }

    def calculate_concentration(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Top 10 holdings and their total weight.
        Aggregates duplicate tickers (e.g., SPAXX across multiple accounts).
        """
        # Aggregate by ticker to consolidate duplicates
        aggregated = df.groupby('ticker').agg({
            'weight': 'sum',
            'asset_type': 'first'  # Keep first asset_type
        }).reset_index()
        
        top_10 = aggregated.sort_values('weight', ascending=False).head(10)
        
        return {
            "top_10_weight": float(top_10['weight'].sum()),
            "top_holdings": top_10[['ticker', 'weight']].to_dict(orient='records')
        }

    def calculate_beta(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculates portfolio beta relative to SPY.
        Note: yfinance has Python 3.9 compatibility issues.
        For now, return a placeholder and note.
        """
        # Attempt to use yfinance, but handle import errors gracefully
        try:
            import yfinance as yf
        except Exception as e:
            return {
                "beta": None,
                "note": f"Beta calculation unavailable: yfinance import failed ({type(e).__name__})"
            }

        tickers = df['ticker'].unique().tolist()
        if not tickers:
            return {"beta": 0.0}

        # Ensure SPY is in the list for benchmark
        all_tickers = tickers + ['SPY']
        
        try:
            # Fetch 1y history
            data = yf.download(all_tickers, period="1y", interval="1d", progress=False)['Adj Close']
            
            if data.empty:
                return {"beta": 0.0, "note": "No data fetched"}

            # Calculate Daily Returns
            returns = data.pct_change().dropna()
            
            if 'SPY' not in returns.columns:
                 return {"beta": 0.0, "note": "SPY data missing for benchmark"}
            
            benchmark_returns = returns['SPY']
            
            # Calculate weighted portfolio returns
            portfolio_returns = pd.Series(0.0, index=returns.index)
            
            for index, row in df.iterrows():
                ticker = row['ticker']
                if ticker in returns.columns:
                    portfolio_returns += returns[ticker] * row['weight']
            
            # Calculate Beta
            covariance = np.cov(portfolio_returns, benchmark_returns)[0][1]
            benchmark_variance = np.var(benchmark_returns)
            
            if benchmark_variance == 0:
                beta = 0.0
            else:
                beta = covariance / benchmark_variance
                
            return {
                "beta": float(beta),
                "benchmark": "SPY",
                "period": "1y"
            }
            
        except Exception as e:
            print(f"Error calculating beta: {e}")
            return {"beta": None, "error": str(e)}
