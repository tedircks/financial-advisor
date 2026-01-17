import pandas as pd
import math
from typing import List, Dict
from sqlalchemy.orm import Session
from ..database import Portfolio, Holding

def clean_currency(val):
    try:
        if pd.isna(val):
            return 0.0
        val_str = str(val)
        return float(val_str.replace('$', '').replace(',', '').strip())
    except ValueError as e:
        print(f"DEBUG: clean_currency failed for value: {val!r}, type: {type(val)}, error: {e}")
        return 0.0

def clean_percent(val):
    try:
        if pd.isna(val):
            return 0.0
        val_str = str(val)
        return float(val_str.replace('%', '').strip())
    except ValueError:
        return 0.0

def parse_portfolio_csv(file_path: str) -> List[Dict]:
    """
    Parses the specific portfolio CSV format.
    """
    try:
        # Read CSV. The file might have empty lines at the end, handling that automatically.
        # index_col=False forces pandas to not use the first column as the index, 
        # which fixes issues when data rows have a trailing comma but headers don't.
        df = pd.read_csv(file_path, index_col=False)
        
        # Normalize columns: lower case, strip, replace spaces with underscores, remove special chars if needed
        # But we need to be careful not to break existing logic. 
        # Better: create a mapping helper.
        
        normalized_data = []

        # Helper to get value from row with multiple possible keys
        def get_val(row, keys):
            for k in keys:
                if k in row:
                    return row[k]
            return None

        for idx, row in df.iterrows():
            try:
                holding = {}
                
                # 'Account Name' -> account_name
                # Try 'Account Name', 'account_name', 'Account', 'account'
                holding['account_name'] = get_val(row, ['Account Name', 'account_name', 'Account', 'account'])
                
                # 'Symbol' -> ticker
                holding['ticker'] = row.get('Symbol')
                if pd.isna(holding['ticker']):
                    continue 
                    
                holding['description'] = row.get('Description')
                
                # Cleaning and Parsing numerics
                current_value = clean_currency(row.get('Current Value'))
                holding['current_value'] = current_value
                
                last_price = clean_currency(row.get('Last Price'))
                
                # Use clean_currency for quantity to handle thousands separators or accidental currency symbols
                # We expect simple numbers but robustness helps
                quantity_raw = row.get('Quantity')
                if isinstance(quantity_raw, str):
                    quantity_val = clean_currency(quantity_raw)
                else:
                    quantity_val = float(quantity_raw) if pd.notnull(quantity_raw) and quantity_raw != '' else None

                # Special handling for Cash positions
                is_cash = False
                asset_type = row.get('Type', '')
                if pd.isna(asset_type):
                    asset_type = ''
                
                if 'SPAXX' in str(holding['ticker']) or 'Cash' in str(asset_type) or 'Money Market' in str(row.get('Description', '')):
                     is_cash = True

                if (quantity_val is None or quantity_val == 0) and is_cash:
                     # Infer quantity from current value
                     holding['quantity'] = current_value
                     holding['current_price'] = 1.0
                else:
                     holding['quantity'] = quantity_val if quantity_val is not None else 0.0
                     holding['current_price'] = last_price
            
            except Exception as inner_e:
                print(f"DEBUG: Error parsing row {idx}: {inner_e}")
                print(f"Row data: {row.to_dict()}")
                continue
            
            # Other fields
            holding['last_price_change'] = clean_currency(row.get('Last Price Change'))
            holding['today_gain_loss_dollar'] = clean_currency(row.get("Today's Gain/Loss Dollar"))
            holding['today_gain_loss_percent'] = clean_percent(row.get("Today's Gain/Loss Percent"))
            holding['total_gain_loss_dollar'] = clean_currency(row.get("Total Gain/Loss Dollar"))
            holding['total_gain_loss_percent'] = clean_percent(row.get("Total Gain/Loss Percent"))
            holding['percent_of_account'] = clean_percent(row.get("Percent Of Account"))
            holding['cost_basis_total'] = clean_currency(row.get("Cost Basis Total"))
            holding['avg_cost'] = clean_currency(row.get("Average Cost Basis"))
            holding['asset_type'] = asset_type
            
            # For backward compatibility / MVP unified field
            holding['sector'] = asset_type 

            normalized_data.append(holding)
            
        return normalized_data

    except Exception as e:
        print(f"Error parsing CSV: {e}")
        raise e

def parse_portfolio_excel(file_path: str) -> List[Dict]:
    """
    Parses an Excel file to extract holdings.
    Expected columns: 'Symbol', 'Quantity', 'Cost Basis' (or similar).
    """
    try:
        df = pd.read_excel(file_path)
        
        # Normalize columns (simple normalization)
        df.columns = [c.strip().lower().replace(' ', '_') for c in df.columns]
        
        # Map common column names
        column_map = {
            'symbol': 'ticker',
            'ticker': 'ticker',
            'quantity': 'quantity',
            'qty': 'quantity',
            'shares': 'quantity',
            'cost_basis': 'avg_cost',
            'avg_cost': 'avg_cost',
            'average_cost': 'avg_cost',
            'sector': 'sector'
        }
        
        normalized_data = []
        
        for _, row in df.iterrows():
            holding = {}
            for col in df.columns:
                if col in column_map:
                    holding[column_map[col]] = row[col]
            
            # Simple validation
            if 'ticker' in holding and 'quantity' in holding:
                normalized_data.append(holding)
                
        return normalized_data

    except Exception as e:
        print(f"Error parsing Excel: {e}")
        raise e

def save_portfolio(session: Session, name: str, holdings_data: List[Dict]) -> Portfolio:
    """
    Saves parsed holdings to the database under a new Portfolio.
    """
    # Check for existing Portfolio
    portfolio = session.query(Portfolio).filter(Portfolio.name == name).first()
    
    if portfolio:
        # Clear existing holdings for this portfolio to replace with new data
        session.query(Holding).filter(Holding.portfolio_id == portfolio.id).delete()
    else:
        # Create new Portfolio
        portfolio = Portfolio(name=name)
        session.add(portfolio)
    
    session.commit()
    session.refresh(portfolio)
    
    # Add Holdings
    for item in holdings_data:
        holding = Holding(
            portfolio_id=portfolio.id,
            ticker=str(item.get('ticker', 'UNKNOWN')).upper(),
            quantity=float(item.get('quantity', 0)),
            avg_cost=float(item.get('avg_cost', 0)),
            current_price=float(item.get('current_price', 0)),
            sector=item.get('sector', None),
            
            # New Fields
            account_name=item.get('account_name'),
            description=item.get('description'),
            last_price_change=item.get('last_price_change'),
            current_value=item.get('current_value'),
            today_gain_loss_dollar=item.get('today_gain_loss_dollar'),
            today_gain_loss_percent=item.get('today_gain_loss_percent'),
            total_gain_loss_dollar=item.get('total_gain_loss_dollar'),
            total_gain_loss_percent=item.get('total_gain_loss_percent'),
            percent_of_account=item.get('percent_of_account'),
            cost_basis_total=item.get('cost_basis_total'),
            asset_type=item.get('asset_type')
        )
        session.add(holding)
    
    session.commit()
    return portfolio
