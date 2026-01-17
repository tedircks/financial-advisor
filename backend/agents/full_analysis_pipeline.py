from typing import TypedDict, List, Dict, Annotated
import operator
from langgraph.graph import StateGraph, END
from .investment_analyst import InvestmentAnalyst
from .macro_sentiment import MacroSentimentAgent
from .tax_loss import TaxLossHarvester
from .risk_manager import RiskManager

class AgentState(TypedDict):
    portfolio_name: str
    holdings: List[Dict]
    cash_balance: float
    total_value: float
    
    # Agent Outputs
    analyst_signals: Annotated[List[Dict], operator.add] # Append signals
    macro_assessment: Dict
    tax_harvest_candidates: List[Dict]
    proposed_trades: List[Dict]
    final_trades: List[Dict]

# Initialize Agents
analyst = InvestmentAnalyst()
macro_agent = MacroSentimentAgent()
tax_agent = TaxLossHarvester()
risk_manager = RiskManager()

# Node Functions
def run_analyst(state: AgentState):
    signals = []
    # For MVP, just analyze first 3 holdings to save time/tokens
    holdings = state.get('holdings', [])
    for h in holdings[:3]:
        ticker = h['ticker']
        result = analyst.analyze_ticker(ticker)
        if result:
            signals.append(result)
    return {"analyst_signals": signals}

def run_macro(state: AgentState):
    result = macro_agent.analyze_macro()
    return {"macro_assessment": result}

def run_tax(state: AgentState):
    holdings = state.get('holdings', [])
    result = tax_agent.analyze_holdings(holdings)
    return {"tax_harvest_candidates": result.get('harvest_candidates', [])}

def synthesize_trades(state: AgentState):
    """
    Combines Analyst Signals + Macro Context + Tax Opportunities.
    """
    signals = state.get('analyst_signals', [])
    macro = state.get('macro_assessment', {})
    tax_candidates = state.get('tax_harvest_candidates', [])
    
    proposed = []
    
    # 1. Prioritize Tax Loss Harvesting
    for tax_trade in tax_candidates:
        proposed.append({
            "ticker": tax_trade['ticker'],
            "action": "SELL",
            "quantity": "ALL", # Simplify for MVP
            "reason": "Tax Loss Harvest"
        })
        
    # 2. Add Analyst "Strong Buy" signals
    market_condition = macro.get('condition', 'CHOPPY')
    
    for sig in signals:
        if sig.get('signal') == 'BUY' and sig.get('conviction', 0) >= 8:
            # Check Macro Alignment
            if market_condition == 'BEAR':
                continue # Skip buying in Bear market unless super high conviction?
                
            proposed.append({
                "ticker": sig['ticker'],
                "action": "BUY",
                "quantity": 10, # Placeholder size
                "price": sig.get('target_price', 0),
                "reason": f"High conviction BUY. {sig.get('rationale')}"
            })
            
    return {"proposed_trades": proposed}

def run_risk(state: AgentState):
    proposed = state.get('proposed_trades', [])
    final = []
    
    # Mock Portfolio State for Risk Check
    p_state = {
        "total_value": state.get('total_value', 100000),
        "cash": state.get('cash_balance', 5000),
        "holdings": state.get('holdings', [])
    }
    
    for trade in proposed:
        # Resolve 'ALL' quantity
        if trade.get('quantity') == 'ALL':
             # Find holding logic... skipped for brevity, approve strict sells
             final.append(trade)
             continue
             
        decision = risk_manager.review_trade(trade, p_state)
        if decision['approved']:
            final.append(trade)
        elif decision.get('suggested_quantity'):
            trade['quantity'] = decision['suggested_quantity']
            trade['reason'] += " (Reduced by Risk Manager)"
            final.append(trade)
            
    return {"final_trades": final}

# Build Graph
workflow = StateGraph(AgentState)

workflow.add_node("analyst", run_analyst)
workflow.add_node("macro", run_macro)
workflow.add_node("tax", run_tax)
workflow.add_node("synthesis", synthesize_trades)
workflow.add_node("risk", run_risk)

# Edges
workflow.set_entry_point("macro") # Start generic
workflow.add_edge("macro", "analyst") # Force sequential for now to avoid threading issues in local dev
workflow.add_edge("analyst", "tax")
workflow.add_edge("tax", "synthesis")
workflow.add_edge("synthesis", "risk")
workflow.add_edge("risk", END)

app = workflow.compile()
