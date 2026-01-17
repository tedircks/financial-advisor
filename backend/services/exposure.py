"""
Exposure Calculator - Computes look-through sector and stock exposure
"""
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from collections import defaultdict

from ..database import Portfolio, Holding, ETFHolding, ETFSectorWeight
from .etf_service import ETFService


class ExposureCalculator:
    def __init__(self, session: Session):
        self.session = session
        self.etf_service = ETFService(session)
    
    def _is_etf(self, ticker: str) -> bool:
        """Delegate to ETF service"""
        return self.etf_service._is_etf(ticker)
    
    def _get_holding_value(self, holding: Holding) -> float:
        """Get the current value of a holding"""
        if holding.current_value and holding.current_value > 0:
            return holding.current_value
        if holding.quantity and holding.current_price:
            return holding.quantity * holding.current_price
        return 0.0
    
    def calculate_sector_exposure(
        self, 
        portfolio_id: int, 
        look_through: bool = True,
        account: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Calculate sector exposure for a portfolio.
        If look_through=True, expands ETFs to their underlying sector allocations.
        """
        portfolio = self.session.query(Portfolio).filter(
            Portfolio.id == portfolio_id
        ).first()
        
        if not portfolio:
            return {"error": "Portfolio not found"}
        
        holdings = portfolio.holdings
        if account and account != 'All':
            holdings = [h for h in holdings if h.account_name == account]
        
        # Calculate total portfolio value
        total_value = sum(self._get_holding_value(h) for h in holdings)
        if total_value == 0:
            return {"error": "Portfolio has no value"}
        
        sector_exposure = defaultdict(float)
        
        for holding in holdings:
            if not holding.ticker:
                continue
                
            holding_value = self._get_holding_value(holding)
            holding_weight = holding_value / total_value
            ticker = holding.ticker.upper()
            
            # Skip cash/money market
            if 'SPAXX' in ticker or 'FDRXX' in ticker:
                sector_exposure['Cash'] += holding_weight
                continue
            
            if look_through and self._is_etf(ticker):
                # Get cached sector weights for this ETF
                sector_weights = self.etf_service.get_cached_sector_weights(ticker)
                
                if sector_weights:
                    for sw in sector_weights:
                        # ETF weight in portfolio × sector weight in ETF
                        sector_exposure[sw.sector] += holding_weight * sw.weight
                else:
                    # No sector data cached, treat as single "ETF" sector
                    sector_exposure[f'ETF: {ticker}'] += holding_weight
            else:
                # Individual stock - would need sector lookup
                # For now, classify as "Individual Stocks" or use holding.sector
                sector = holding.sector if holding.sector else 'Individual Stocks'
                sector_exposure[sector] += holding_weight
        
        # Convert to list format for treemap
        exposure_list = [
            {
                "name": sector,
                "value": round(weight * 100, 2),  # Convert to percentage
                "weight": weight
            }
            for sector, weight in sorted(
                sector_exposure.items(), 
                key=lambda x: x[1], 
                reverse=True
            )
        ]
        
        return {
            "total_value": total_value,
            "look_through": look_through,
            "sectors": exposure_list
        }
    
    def calculate_stock_exposure(
        self, 
        portfolio_id: int, 
        look_through: bool = True,
        account: Optional[str] = None,
        top_n: int = 25
    ) -> Dict[str, Any]:
        """
        Calculate individual stock exposure for a portfolio.
        If look_through=True, expands ETFs to their underlying holdings.
        """
        portfolio = self.session.query(Portfolio).filter(
            Portfolio.id == portfolio_id
        ).first()
        
        if not portfolio:
            return {"error": "Portfolio not found"}
        
        holdings = portfolio.holdings
        if account and account != 'All':
            holdings = [h for h in holdings if h.account_name == account]
        
        # Calculate total portfolio value
        total_value = sum(self._get_holding_value(h) for h in holdings)
        if total_value == 0:
            return {"error": "Portfolio has no value"}
        
        stock_exposure = defaultdict(lambda: {"weight": 0.0, "value": 0.0, "name": ""})
        
        for holding in holdings:
            if not holding.ticker:
                continue
                
            holding_value = self._get_holding_value(holding)
            holding_weight = holding_value / total_value
            ticker = holding.ticker.upper()
            
            # Skip cash/money market
            if 'SPAXX' in ticker or 'FDRXX' in ticker:
                stock_exposure['CASH']['weight'] += holding_weight
                stock_exposure['CASH']['value'] += holding_value
                stock_exposure['CASH']['name'] = 'Cash & Money Market'
                continue
            
            if look_through and self._is_etf(ticker):
                # Get cached holdings for this ETF
                etf_holdings = self.etf_service.get_cached_holdings(ticker)
                
                if etf_holdings:
                    for eh in etf_holdings:
                        if not eh.holding_ticker:
                            continue
                        underlying_ticker = eh.holding_ticker.upper()
                        # ETF weight in portfolio × stock weight in ETF
                        stock_weight = holding_weight * eh.weight
                        stock_value = holding_value * eh.weight
                        
                        stock_exposure[underlying_ticker]['weight'] += stock_weight
                        stock_exposure[underlying_ticker]['value'] += stock_value
                        if not stock_exposure[underlying_ticker]['name']:
                            stock_exposure[underlying_ticker]['name'] = eh.holding_name or underlying_ticker
                else:
                    # No holdings data cached, show ETF as-is
                    stock_exposure[ticker]['weight'] += holding_weight
                    stock_exposure[ticker]['value'] += holding_value
                    stock_exposure[ticker]['name'] = holding.description or ticker
            else:
                # Individual stock
                stock_exposure[ticker]['weight'] += holding_weight
                stock_exposure[ticker]['value'] += holding_value
                stock_exposure[ticker]['name'] = holding.description or ticker
        
        # Sort by weight and get top N
        sorted_stocks = sorted(
            [
                {
                    "ticker": ticker,
                    "name": data['name'],
                    "value": round(data['value'], 2),
                    "weight": round(data['weight'] * 100, 2)  # Convert to percentage
                }
                for ticker, data in stock_exposure.items()
            ],
            key=lambda x: x['weight'],
            reverse=True
        )
        
        top_stocks = sorted_stocks[:top_n]
        other_weight = sum(s['weight'] for s in sorted_stocks[top_n:])
        
        if other_weight > 0:
            top_stocks.append({
                "ticker": "OTHER",
                "name": f"Other ({len(sorted_stocks) - top_n} stocks)",
                "value": sum(s['value'] for s in sorted_stocks[top_n:]),
                "weight": round(other_weight, 2)
            })
        
        return {
            "total_value": total_value,
            "look_through": look_through,
            "total_stocks": len(stock_exposure),
            "stocks": top_stocks
        }
