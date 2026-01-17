from typing import List, Dict
from ..services.fmp_service import FMPService
from ..services.search_service import SearchService

class RiskManager:
    def __init__(self, max_pos_size_pct=0.15, max_sector_pct=0.35, min_cash_pct=0.05):
        self.max_pos_size_pct = max_pos_size_pct
        self.max_sector_pct = max_sector_pct
        self.min_cash_pct = min_cash_pct
        self.fmp = FMPService()
        self.search = SearchService()

    def review_trade(self, trade_proposal: Dict, portfolio_state: Dict) -> Dict:
        """
        Reviews a proposed trade against risk limits.
        Proposal: {'ticker': 'AAPL', 'action': 'BUY', 'quantity': 10, 'price': 150}
        Portfolio State: {'total_value': 100000, 'cash': 5000, 'holdings': [...]}
        """
        
        ticker = trade_proposal.get('ticker')
        action = trade_proposal.get('action')
        quantity = trade_proposal.get('quantity', 0)
        price = trade_proposal.get('price', 0)
        
        total_value = portfolio_state.get('total_value', 1.0) # Avoid div/0
        
        # --- DATA-DRIVEN RISK CHECKS (FMP + SEARCH) ---
        risk_warnings = []
        
        # 1. Quantitative Risk (Beta)
        try:
            profile = self.fmp.get_company_profile(ticker)
            if profile:
                beta = float(profile.get('beta', 1.0) or 1.0)
                if beta > 1.5:
                    risk_warnings.append(f"High Volatility Warning: {ticker} has a Beta of {beta:.2f}.")
        except Exception as e:
            print(f"RiskManager: Could not fetch FMP data for {ticker}: {e}")

        # 2. Qualitative Risk (Search)
        if action == "BUY":
            try:
                # Quick search for red flags
                search_query = f"{ticker} stock major risks lawsuits bankruptcy fraud recent news"
                search_result = self.search.search(search_query)
                answer = search_result.get('answer', '').lower()
                
                # Simple keyword scanning (Agentic way would be to ask LLM to verify, but this is fast)
                red_flags = ["bankruptcy", "fraud", "investigation", "lawsuit", "class action", "accounting irregularities"]
                found_flags = [flag for flag in red_flags if flag in answer]
                
                if found_flags:
                    risk_warnings.append(f"NEWS ALERT: Search detected potential issues: {', '.join(found_flags[:3])}. Please check news.")
            except Exception as e:
                print(f"RiskManager: Search check failed: {e}")
        
        if action == "BUY":
            trade_value = quantity * price
            
            # Check 1: Cash Balance
            current_cash = portfolio_state.get('cash', 0)
            if current_cash - trade_value < (total_value * self.min_cash_pct):
                return {
                    "approved": False,
                    "reason": "Trade would reduce cash below minimum threshold.",
                    "warnings": risk_warnings
                }
                
            # Check 2: Position Concentration (Post-Trade)
            # Need to know existing position
            existing_value = 0
            for h in portfolio_state.get('holdings', []):
                if h['ticker'] == ticker:
                    existing_value = h['quantity'] * h['current_price']
                    break
            
            new_position_value = existing_value + trade_value
            if new_position_value / total_value > self.max_pos_size_pct:
                # Suggest reduction
                max_allowed_value = total_value * self.max_pos_size_pct
                allowed_add = max(0, max_allowed_value - existing_value)
                max_qty = int(allowed_add / price)
                
                return {
                    "approved": False,
                    "reason": f"Concentration limit exceeded. Max add: {max_qty} shares.",
                    "suggested_quantity": max_qty,
                    "warnings": risk_warnings
                }
                
        # If we get here, math checks passed. Return warnings if any.
        response = {"approved": True, "reason": "Passed position sizing checks."}
        if risk_warnings:
            response["reason"] += f" BUT: {'; '.join(risk_warnings)}"
            response["warnings"] = risk_warnings
            
        return response
