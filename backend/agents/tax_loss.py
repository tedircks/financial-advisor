from typing import List, Dict
from ..services.fmp_service import FMPService
from ..services.search_service import SearchService

class TaxLossHarvester:
    def __init__(self, loss_threshold_pct=0.05, min_loss_usd=1000):
        self.loss_threshold_pct = loss_threshold_pct
        self.min_loss_usd = min_loss_usd
        self.fmp = FMPService()
        self.search = SearchService()

    def analyze_holdings(self, holdings: List[Dict]) -> Dict:
        """
        Scans holdings for tax-loss opportunities.
        Expects keys: 'ticker', 'avg_cost', 'current_price', 'quantity'
        """
        harvest_candidates = []
        
        for h in holdings:
            ticker = h.get('ticker')
            avg_cost = h.get('avg_cost', 0)
            current_price = h.get('current_price', 0)
            quantity = h.get('quantity', 0)
            
            if avg_cost == 0 or quantity == 0:
                continue
                
            market_value = current_price * quantity
            cost_basis = avg_cost * quantity
            unrealized_pl = market_value - cost_basis
            unrealized_pl_pct = unrealized_pl / cost_basis
            
            # Check for Loss Conditions
            if (unrealized_pl < -self.min_loss_usd) and (unrealized_pl_pct < -self.loss_threshold_pct):
                # Try to find a substitute idea
                substitute = "SPY (Safe Fallback)"
                try:
                    profile = self.fmp.get_company_profile(ticker)
                    if profile:
                        sector = profile.get('sector')
                        top_peers = {
                            "Technology": "QQQ",
                            "Healthcare": "XLV", 
                            "Financial Services": "XLF",
                            "Energy": "XLE",
                        }
                        substitute = top_peers.get(sector, "SPY")
                except:
                    pass
                
                # Check for Complexity (Search)
                rationale = f"Loss of ${abs(round(unrealized_pl, 2))} exceeds threshold."
                try:
                    # Quick check for things that make harvesting hard (mergers, spinoffs, wash sale violations in news)
                    res = self.search.search(f"{ticker} stock wash sale risk merger spinoff news")
                    answer = res.get("answer", "").lower()
                    if "merger" in answer or "spinoff" in answer or "acquisition" in answer:
                        rationale += " WARNING: Recent corporate action detected (Merger/Spinoff). Verify cost basis manually."
                except:
                    pass
                
                harvest_candidates.append({
                    "ticker": ticker,
                    "unrealized_loss": round(unrealized_pl, 2),
                    "loss_pct": round(unrealized_pl_pct * 100, 2),
                    "action": "HARVEST",
                    "rationale": rationale,
                    "suggestion": f"consider rotating into {substitute} to maintain exposure"
                })
                
        return {"harvest_candidates": harvest_candidates}
