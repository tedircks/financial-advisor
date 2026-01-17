from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel

from ..database import Portfolio
from ..dependencies import get_db
from ..services.analytics import AnalyticsService
from ..services.exposure import ExposureCalculator
from ..services.etf_service import ETFService
from ..agents.full_analysis_pipeline import app as agent_app

router = APIRouter(
    tags=["analysis"]
)

@router.get("/portfolio/{portfolio_id}/analytics")
def get_portfolio_analytics(portfolio_id: int, account: str = None, db: Session = Depends(get_db)):
    """
    Get calculated analytics for a portfolio.
    """
    service = AnalyticsService(db)
    return service.get_portfolio_analytics(portfolio_id, account=account)

@router.post("/run-analysis/{portfolio_id}")
def run_analysis(portfolio_id: int, account: str = None, db: Session = Depends(get_db)):
    """
    Triggers the Full Agentic Workflow for a given portfolio.
    Optionally filters by account.
    """
    portfolio = db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    # Construct Agent State
    holdings_list = []
    total_value = 0
    
    # Filter holdings if account is specified
    holdings = portfolio.holdings
    if account and account != 'All':
        holdings = [h for h in holdings if h.account_name == account]

    for h in holdings:
        # Mock current price if missing (for MVP)
        price = h.current_price if h.current_price else h.avg_cost
        val = price * h.quantity
        total_value += val
        
        holdings_list.append({
            "ticker": h.ticker,
            "quantity": h.quantity,
            "avg_cost": h.avg_cost,
            "current_price": price # In real app, fetch live
        })

    initial_state = {
        "portfolio_name": portfolio.name,
        "holdings": holdings_list,
        "cash_balance": 5000.0, # Mock cash
        "total_value": total_value + 5000.0,
        "analyst_signals": [],
        "macro_assessment": {},
        "tax_harvest_candidates": [],
        "proposed_trades": [],
        "final_trades": []
    }
    
    try:
        result = agent_app.invoke(initial_state)
        
        return {
            "status": "completed",
            "macro_context": result.get("macro_assessment"),
            "proposed_trades": result.get("final_trades"),
            "analyst_signals": result.get("analyst_signals")
        }
        
    except Exception as e:
        print(f"Agent Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============ ETF Exposure Endpoints ============

@router.get("/api/exposure/sectors")
def get_sector_exposure(
    portfolio_id: int = 1,
    look_through: bool = True,
    account: str = None,
    db: Session = Depends(get_db)
):
    """
    Get sector exposure for a portfolio.
    If look_through=True, expands ETFs to their underlying sector allocations.
    """
    calculator = ExposureCalculator(db)
    return calculator.calculate_sector_exposure(portfolio_id, look_through, account)


@router.get("/api/exposure/stocks")
def get_stock_exposure(
    portfolio_id: int = 1,
    look_through: bool = True,
    account: str = None,
    top_n: int = 25,
    db: Session = Depends(get_db)
):
    """
    Get individual stock exposure for a portfolio.
    If look_through=True, expands ETFs to their underlying holdings.
    """
    calculator = ExposureCalculator(db)
    return calculator.calculate_stock_exposure(portfolio_id, look_through, account, top_n)


@router.get("/api/etf/refresh-status")
def get_etf_refresh_status(portfolio_id: int = 1, db: Session = Depends(get_db)):
    """
    Check which ETFs in the portfolio need data refresh.
    """
    service = ETFService(db)
    stale_etfs = service.get_stale_etfs(portfolio_id)
    all_etfs = service.get_portfolio_etfs(portfolio_id)
    
    return {
        "total_etfs": len(all_etfs),
        "stale_count": len(stale_etfs),
        "stale_etfs": stale_etfs,
        "all_etfs": all_etfs
    }


class RefreshRequest(BaseModel):
    etf_tickers: Optional[List[str]] = None  # If None, refresh all stale
    force: bool = False  # If True, refresh even if not stale


@router.post("/api/etf/refresh")
def refresh_etf_data(
    request: RefreshRequest,
    portfolio_id: int = 1,
    db: Session = Depends(get_db)
):
    """
    Refresh ETF holdings and sector data from FMP API.
    """
    service = ETFService(db)
    
    if request.etf_tickers:
        results = [service.refresh_etf(ticker) for ticker in request.etf_tickers]
    else:
        results = service.refresh_portfolio_etfs(portfolio_id, force=request.force)
    
    return {
        "status": "completed",
        "refreshed": results
    }
