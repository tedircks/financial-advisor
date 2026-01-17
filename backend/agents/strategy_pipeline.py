from typing import TypedDict, List, Dict
from langgraph.graph import StateGraph, END
from .investment_analyst import InvestmentAnalyst
from .macro_sentiment import MacroSentimentAgent

class StrategyState(TypedDict):
    # Inputs
    user_query: str
    
    # Process Data
    macro_regime: str
    sector_bias: str
    target_sectors: List[str]
    sector_picks: List[Dict]
    
    # Output
    final_report: str

# Initialize Agents
analyst = InvestmentAnalyst()
macro_agent = MacroSentimentAgent()

# --- Nodes ---

def run_macro_strategy(state: StrategyState):
    print("Strategy: Assessing Macro Environment...")
    analysis = macro_agent.analyze_macro()
    return {
        "macro_regime": analysis.get("condition", "CHOPPY"),
        "sector_bias": analysis.get("sector_bias", "Balanced"),
        "target_sectors": analysis.get("recommended_sectors", ["Technology", "Healthcare"]) # Default fallback
    }

def run_sector_picking(state: StrategyState):
    sectors = state.get("target_sectors", [])
    print(f"Strategy: Hunting for picks in {sectors}...")
    
    picks = []
    # Limit to top 2 sectors to save time
    for sector in sectors[:2]:
        pick = analyst.generate_sector_picks(sector)
        if pick and "ticker" in pick:
            picks.append(pick)
            
    return {"sector_picks": picks}

def synthesize_report(state: StrategyState):
    regime = state.get("macro_regime")
    bias = state.get("sector_bias")
    picks = state.get("sector_picks", [])
    
    report = f"## Market Strategy 2026\n\n"
    report += f"**Market Regime**: {regime}\n"
    report += f"**Sector Positioning**: {bias}\n\n"
    
    report += "### Top Investment Ideas\n"
    if not picks:
        report += "No high-conviction ideas found right now. Consider holding cash or broad indices.\n"
    else:
        for p in picks:
            ticker = p['ticker']
            analysis = p['analysis']
            thesis = analysis.get('investment_thesis', analysis.get('rationale', ' Strong fundamentals.'))
            target = analysis.get('target_price', 'N/A')
            report += f"- **{ticker}** ({p.get('analysis', {}).get('sector', 'Unknown')})\n"
            report += f"  - **Conviction**: {analysis.get('conviction', '?')}/10\n"
            report += f"  - **Thesis**: {thesis}\n"
            report += f"  - **Target**: ${target}\n\n"
            
    return {"final_report": report}

# --- Graph ---

workflow = StateGraph(StrategyState)

workflow.add_node("macro_strategy", run_macro_strategy)
workflow.add_node("picking", run_sector_picking)
workflow.add_node("reporting", synthesize_report)

workflow.set_entry_point("macro_strategy")
workflow.add_edge("macro_strategy", "picking")
workflow.add_edge("picking", "reporting")
workflow.add_edge("reporting", END)

app = workflow.compile()
