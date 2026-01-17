from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
import os
import shutil

from ..database import Portfolio, Holding
from ..dependencies import get_db
from ..services.ingestion import parse_portfolio_excel, parse_portfolio_csv, save_portfolio
# Note: relative imports assume this file is in backend/routers/

router = APIRouter(
    tags=["portfolio"]
)

@router.post("/upload-portfolio")
def upload_portfolio(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Uploads an Excel or CSV file containing portfolio data.
    """
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(status_code=400, detail="Invalid file format. Please upload an Excel or CSV file.")

    # Save file temporarily - Ensure temp_uploads exists relative to CWD or use absolute path
    # Using relative path from where main.py is run (usually project root or backend root)
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    file_path = os.path.join(temp_dir, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Process file
    try:
        # Ingestion service is in ..services.ingestion
        if file.filename.endswith('.csv'):
             holdings_data = parse_portfolio_csv(file_path)
        else:
             holdings_data = parse_portfolio_excel(file_path)
        
        # Create a default portfolio name based on filename/date
        portfolio_name = f"Portfolio_{file.filename}_{os.path.basename(file_path)}"
        
        # save_portfolio is imported from service
        saved_portfolio = save_portfolio(db, portfolio_name, holdings_data)
        
        return {
            "status": "success",
            "portfolio_id": saved_portfolio.id,
            "holdings_count": len(saved_portfolio.holdings),
            "message": "Portfolio uploaded and parsed successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")
    finally:
        # Cleanup
        if os.path.exists(file_path):
            os.remove(file_path)

@router.get("/portfolio/{portfolio_id}")
def get_portfolio(portfolio_id: int, db: Session = Depends(get_db)):
    """
    Fetch portfolio details and holdings.
    """
    portfolio = db.query(Portfolio).filter(Portfolio.id == portfolio_id).first()
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    
    return {
        "id": portfolio.id,
        "name": portfolio.name,
        "created_at": portfolio.created_at,
        "holdings": [
            {
                "ticker": h.ticker,
                "quantity": h.quantity,
                "avg_cost": h.avg_cost,
                "current_price": h.current_price,
                "current_value": h.current_value,
                "total_gain_loss_dollar": h.total_gain_loss_dollar,
                "total_gain_loss_percent": h.total_gain_loss_percent,
                "account_name": h.account_name,
                "description": h.description,
                "asset_type": h.asset_type,
                "percent_of_account": h.percent_of_account
            } for h in portfolio.holdings
        ]
    }

@router.get("/accounts")
def get_accounts(db: Session = Depends(get_db)):
    """
    Fetch unique account names from all holdings.
    """
    accounts = db.query(Holding.account_name).distinct().all()
    return [a[0] for a in accounts if a[0]]

@router.get("/holdings")
def get_holdings(account: str = None, db: Session = Depends(get_db)):
    """
    Fetch all holdings, optionally filtered by account name.
    If account is 'All', aggregates holdings by ticker.
    """
    query = db.query(Holding)
    if account and account != 'All':
        query = query.filter(Holding.account_name == account)
    
    holdings = query.all()
    
    if account == 'All':
        # Aggregation Logic
        aggregated = {}
        for h in holdings:
            ticker = h.ticker
            if ticker not in aggregated:
                aggregated[ticker] = {
                    "ticker": ticker,
                    "quantity": 0.0,
                    "total_cost": 0.0, 
                    "current_price": h.current_price, 
                    "current_value": 0.0,
                    "total_gain_loss_dollar": 0.0,
                    "total_gain_loss_percent_weighted_sum": 0.0,
                    "account_name": "Aggregate",
                    "count": 0
                }
            
            agg = aggregated[ticker]
            agg["quantity"] += h.quantity
            agg["total_cost"] += (h.avg_cost * h.quantity)
            agg["current_value"] += (h.current_value if h.current_value else 0.0)
            agg["total_gain_loss_dollar"] += (h.total_gain_loss_dollar if h.total_gain_loss_dollar else 0.0)
            
            cost_basis = h.avg_cost * h.quantity
            if h.total_gain_loss_percent is not None:
                agg["total_gain_loss_percent_weighted_sum"] += (h.total_gain_loss_percent * cost_basis)
            
            agg["count"] += 1

        # Finalize aggregation
        holdings_data = []
        for ticker, agg in aggregated.items():
            total_qty = agg["quantity"]
            total_cost = agg["total_cost"]
            
            avg_cost = total_cost / total_qty if total_qty > 0 else 0.0
            
            avg_gain_loss_percent = 0.0
            if total_cost > 0:
                avg_gain_loss_percent = agg["total_gain_loss_percent_weighted_sum"] / total_cost

            holdings_data.append({
                "ticker": ticker,
                "quantity": total_qty,
                "avg_cost": avg_cost,
                "current_price": agg["current_price"],
                "current_value": agg["current_value"],
                "total_gain_loss_dollar": agg["total_gain_loss_dollar"],
                "total_gain_loss_percent": avg_gain_loss_percent,
                "account_name": "Aggregate"
            })
        
        return holdings_data

    # Standard non-aggregated return
    holdings_data = []
    for h in holdings:
        holdings_data.append({
            "ticker": h.ticker,
            "quantity": h.quantity,
            "avg_cost": h.avg_cost,
            "current_price": h.current_price,
            "current_value": h.current_value,
            "total_gain_loss_dollar": h.total_gain_loss_dollar,
            "total_gain_loss_percent": h.total_gain_loss_percent,
            "account_name": h.account_name
        })
    return holdings_data
