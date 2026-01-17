from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_core.tools import tool
from typing import List, Dict, Optional
import asyncio

from ..config import MODEL_NAME


@tool
def get_portfolios() -> List[Dict]:
    """Get list of all portfolios in the database with their IDs and names."""
    from ..database import SessionLocal, Portfolio
    db = SessionLocal()
    try:
        portfolios = db.query(Portfolio).all()
        return [{"id": p.id, "name": p.name, "created_at": str(p.created_at)} for p in portfolios]
    finally:
        db.close()


@tool
def get_accounts() -> List[str]:
    """Get list of all unique account names (e.g., 'Individual', 'Joint', 'IRA')."""
    from ..database import SessionLocal, Holding
    db = SessionLocal()
    try:
        accounts = db.query(Holding.account_name).distinct().all()
        return [a[0] for a in accounts if a[0]]
    finally:
        db.close()


@tool
def get_holdings(account: Optional[str] = None) -> List[Dict]:
    """Get holdings, optionally filtered by account name. Returns ticker, quantity, cost, value, and gain/loss."""
    from ..database import SessionLocal, Holding
    db = SessionLocal()
    try:
        query = db.query(Holding)
        if account and account.lower() != 'all':
            query = query.filter(Holding.account_name == account)
        holdings = query.all()
        return [{
            "ticker": h.ticker,
            "quantity": h.quantity,
            "avg_cost": h.avg_cost,
            "current_value": h.current_value,
            "gain_loss_dollar": h.total_gain_loss_dollar,
            "gain_loss_percent": h.total_gain_loss_percent,
            "account": h.account_name
        } for h in holdings]
    finally:
        db.close()


@tool
def get_portfolio_summary(account: Optional[str] = None) -> Dict:
    """Get a summary of portfolio performance including total value, total gain/loss, and top holdings."""
    from ..database import SessionLocal, Holding
    db = SessionLocal()
    try:
        query = db.query(Holding)
        if account and account.lower() != 'all':
            query = query.filter(Holding.account_name == account)
        holdings = query.all()
        
        if not holdings:
            return {"error": "No holdings found", "suggestion": "Upload a portfolio CSV first"}
        
        total_value = sum(h.current_value or 0 for h in holdings)
        total_cost = sum((h.avg_cost or 0) * (h.quantity or 0) for h in holdings)
        total_gain = total_value - total_cost
        
        # Top 5 holdings by value
        sorted_holdings = sorted(holdings, key=lambda h: h.current_value or 0, reverse=True)[:5]
        
        return {
            "total_value": round(total_value, 2),
            "total_cost_basis": round(total_cost, 2),
            "total_gain_loss": round(total_gain, 2),
            "total_gain_loss_percent": round((total_gain / total_cost * 100) if total_cost > 0 else 0, 2),
            "num_holdings": len(holdings),
            "top_holdings": [{"ticker": h.ticker, "value": h.current_value} for h in sorted_holdings]
        }
    finally:
        db.close()

@tool
def google_search(query: str) -> Dict:
    """
    Search Google for real-time information about markets, stocks, economic news, or any financial topic.
    Use this for current events, recent news, live market conditions, or information not in the portfolio database.
    Examples: "AAPL stock news today", "Federal Reserve interest rate decision", "S&P 500 performance this week"
    """
    from ..services.search_service import SearchService
    try:
        service = SearchService()
        return service.search(query)
    except Exception as e:
        return {"error": str(e)}


# Agent Invocation Tools - These wrap specialist agents so Orchestrator can invoke them

@tool
def call_investment_analyst(ticker: str) -> Dict:
    """
    Invoke the Investment Analyst to analyze a specific stock ticker for value.
    Returns: signal (BUY/SELL/HOLD), conviction (1-10), rationale, target_price.
    Use this when: User asks about a specific stock, wants buy/sell advice, 
    needs valuation analysis, or asks if they should invest in something.
    Example triggers: "Should I buy AAPL?", "What do you think of Tesla?", "Analyze NVDA"
    """
    from .investment_analyst import InvestmentAnalyst
    analyst = InvestmentAnalyst()
    result = analyst.analyze_ticker(ticker)
    return {"agent": "Investment Analyst", "ticker": ticker, "analysis": result}


@tool
def call_macro_analyst() -> Dict:
    """
    Invoke the Macro Sentiment Agent to assess current market conditions.
    Returns: condition (BULL/BEAR/CHOPPY), sector_bias, summary of the macro environment.
    Use this when: User asks about market outlook, economic conditions, whether it's 
    a good time to invest, or sector recommendations.
    Example triggers: "What's the market looking like?", "Is it a good time to buy?", 
    "What sectors should I focus on?"
    """
    from .macro_sentiment import MacroSentimentAgent
    agent = MacroSentimentAgent()
    result = agent.analyze_macro()
    return {"agent": "Macro Sentiment", "assessment": result}


@tool
def call_risk_manager(ticker: str, action: str, quantity: int, price: float) -> Dict:
    """
    Ask the Risk Manager to review a proposed trade against portfolio risk limits.
    Args: ticker (stock symbol), action (BUY/SELL), quantity (shares), price (per share)
    Returns: approved (bool), reason, suggested_quantity if the trade should be reduced.
    Use this when: Validating if a trade meets risk guidelines before recommending it.
    """
    from .risk_manager import RiskManager
    rm = RiskManager()
    trade_proposal = {"ticker": ticker, "action": action, "quantity": quantity, "price": price}
    # Get portfolio info for risk check
    from ..database import SessionLocal, Holding
    db = SessionLocal()
    try:
        holdings = db.query(Holding).all()
        total_value = sum(h.current_value or 0 for h in holdings)
        cash = 5000.0  # Default cash assumption
        holdings_list = [{"ticker": h.ticker, "quantity": h.quantity, "current_price": h.current_price} for h in holdings]
        portfolio_state = {"total_value": total_value + cash, "cash": cash, "holdings": holdings_list}
        result = rm.review_trade(trade_proposal, portfolio_state)
        return {"agent": "Risk Manager", "trade": trade_proposal, "decision": result}
    finally:
        db.close()


@tool
def call_tax_harvester() -> Dict:
    """
    Ask the Tax Loss Harvester to scan the portfolio for tax optimization opportunities.
    Identifies positions with unrealized losses that could be sold to offset gains.
    Returns: harvest_candidates list with tickers, unrealized loss amounts, and rationale.
    Use this when: User asks about tax optimization, loss harvesting, or tax-efficient strategies.
    Example triggers: "Any tax loss harvesting opportunities?", "How can I reduce my tax bill?"
    """
    from .tax_loss import TaxLossHarvester
    from ..database import SessionLocal, Holding
    
    harvester = TaxLossHarvester()
    db = SessionLocal()
    try:
        holdings = db.query(Holding).all()
        holdings_list = [{
            "ticker": h.ticker,
            "avg_cost": h.avg_cost,
            "current_price": h.current_price,
            "quantity": h.quantity
        } for h in holdings]
        result = harvester.analyze_holdings(holdings_list)
        return {"agent": "Tax Harvester", "analysis": result}
    finally:
        db.close()


@tool
def run_full_portfolio_analysis(account: Optional[str] = None) -> Dict:
    """
    Run a comprehensive portfolio analysis pipeline invoking ALL specialist agents.
    This runs: Macro Analysis → Investment Analysis → Tax Loss Harvesting → Trade Synthesis → Risk Review
    Returns: macro assessment, analyst signals, tax harvesting candidates, and final trade recommendations.
    Use this when: User wants a complete portfolio review, asks for rebalancing suggestions,
    or requests a full investment analysis across their holdings.
    Example triggers: "Analyze my entire portfolio", "What trades should I make?", "Give me a full review",
    "Run a complete analysis", "What should I buy or sell?"
    """
    from .full_analysis_pipeline import app as pipeline_app
    from ..database import SessionLocal, Holding
    
    db = SessionLocal()
    try:
        # Fetch holdings from database
        query = db.query(Holding)
        if account and account.lower() != 'all':
            query = query.filter(Holding.account_name == account)
        holdings = query.all()
        
        if not holdings:
            return {"error": "No holdings found", "suggestion": "Upload a portfolio CSV first"}
        
        # Build holdings list for pipeline
        holdings_list = []
        total_value = 0
        for h in holdings:
            price = h.current_price if h.current_price else h.avg_cost
            val = price * h.quantity if h.quantity else 0
            total_value += val
            holdings_list.append({
                "ticker": h.ticker,
                "quantity": h.quantity,
                "avg_cost": h.avg_cost,
                "current_price": price
            })
        
        # Construct initial state for LangGraph pipeline
        initial_state = {
            "portfolio_name": account or "All",
            "holdings": holdings_list,
            "cash_balance": 5000.0,  # Default assumption
            "total_value": total_value + 5000.0,
            "analyst_signals": [],
            "macro_assessment": {},
            "tax_harvest_candidates": [],
            "proposed_trades": [],
            "final_trades": []
        }
        
        # Run the full analysis pipeline
        result = pipeline_app.invoke(initial_state)
        
        return {
            "agent": "Full Analysis Pipeline",
            "macro_assessment": result.get("macro_assessment"),
            "analyst_signals": result.get("analyst_signals"),
            "tax_harvest_candidates": result.get("tax_harvest_candidates"),
            "recommended_trades": result.get("final_trades")
        }
        
    except Exception as e:
        return {"error": str(e), "suggestion": "Check that portfolio data exists and try again"}
    finally:
        db.close()


@tool
def get_market_strategy() -> Dict:
    """
    Run a high-level Multi-Agent Strategy session to generate new investment ideas for the future.
    Sequence: Macro Agent (Regime/Sectors) -> Investment Analyst (Top Picks per Sector) -> Synthesis.
    Returns: A comprehensive strategy report with specific stock picks for the current market environment.
    Use this when: User asks "What should I buy?", "Where should I invest?", "What is the best strategy for 2026?",
    "Give me some stock picks", "How should I position my portfolio?".
    """
    from .strategy_pipeline import app as strategy_app
    
    try:
        # Run the strategy workflow
        initial_state = {"user_query": "General Strategy"}
        result = strategy_app.invoke(initial_state)
        return {"agent": "Strategy Pipeline", "report": result.get("final_report")}
    except Exception as e:
        return {"error": str(e)}

@tool
def get_etf_details(ticker: str) -> Dict:
    """
    Get details about an ETF's composition (holdings and sector weights).
    Use this when: User asks "What is in VTI?", "Top holdings of QQQ", "Sector breakdown of SPY".
    """
    from ..services.etf_service import ETFService
    from ..database import SessionLocal
    
    db = SessionLocal()
    try:
        service = ETFService(db)
        # Ensure data is fresh
        service.refresh_etf(ticker)
        
        holdings = service.get_cached_holdings(ticker)
        sectors = service.get_cached_sector_weights(ticker)
        
        return {
            "etf": ticker,
            "top_holdings": [{"name": h.holding_name, "ticker": h.holding_ticker, "weight": f"{h.weight*100:.2f}%"} for h in holdings[:10]],
            "sector_allocation": [{"sector": s.sector, "weight": f"{s.weight*100:.2f}%"} for s in sectors]
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()

# All available tools - Database, Research, and Agent Invocation
ORCHESTRATOR_TOOLS = [
    # Database tools
    get_portfolios, get_accounts, get_holdings, get_portfolio_summary, get_etf_details,
    # Research tool  
    google_search,
    # Agent invocation tools
    call_investment_analyst, call_macro_analyst, call_risk_manager, call_tax_harvester,
    # Pipelines
    run_full_portfolio_analysis, get_market_strategy
]


class OrchestratorAgent:
    def __init__(self, model_name=MODEL_NAME):
        self.llm = ChatGoogleGenerativeAI(model=model_name, temperature=0.7)
        self.llm_with_tools = self.llm.bind_tools(ORCHESTRATOR_TOOLS)
        self.conversation_history: List = []
        
        self.system_prompt = """You are the "Orchestrator", the head of an elite team of financial AI agents at a premium wealth management firm.

You coordinate a team of specialist agents, each with unique expertise. Call them when their skills are needed!

YOUR TOOLS:

📊 DATABASE TOOLS (for portfolio data):
- get_portfolios: List all portfolios
- get_accounts: List account types (Individual, IRA, etc.)
- get_holdings: Get detailed holdings (optionally by account)
- get_portfolio_summary: Get high-level portfolio stats
- get_etf_details: Get ETF breakdown (holdings/sectors) -> Use for questions like "What's in VTI?"

🔍 RESEARCH TOOL:
- google_search: Search for market news, stock updates, economic data

🤖 AGENT TEAM (invoke these specialists!):
- call_investment_analyst(ticker): Ask the Investment Analyst to analyze a specific stock
  → Use when: user asks "Should I buy X?", "What about AAPL?", "Analyze TSLA"
  
- call_macro_analyst(): Ask the Macro Sentiment Agent about market conditions
  → Use when: user asks "What's the market outlook?", "Is it a good time to invest?"
  
- call_tax_harvester(): Ask the Tax Loss Harvester to find tax optimization opportunities
  → Use when: user asks about tax loss harvesting, reducing tax bills
  
- call_risk_manager(ticker, action, quantity, price): Ask Risk Manager to review a trade
  → Use when: validating if a proposed trade meets risk guidelines

🔄 WORKFLOWS & STRATEGY:
- run_full_portfolio_analysis(account): Run ALL agents in sequence for comprehensive analysis
  → Use when: user wants a COMPLETE portfolio review on *existing holdings*.
  → Triggers: "Analyze my portfolio", "Review my holdings".

- get_market_strategy(): Run a Multi-Agent Strategy session to find *NEW* ideas.
  → Use when: user asks "What should I buy?", "What is the best strategy?", "Give me stock picks".
  → This invokes Macro Agent (for sectors) -> Analyst (for specific picks).

IMPORTANT GUIDELINES:
1. ALWAYS delegate to specialist agents when their expertise is relevant
2. If the user asks "What should I buy?" -> use get_market_strategy
3. If the user asks "Analyze my portfolio" -> use run_full_portfolio_analysis
4. Inject your personality: You are professional, decisive, and coordinate a high-powered team.
5. Format financial data clearly.
6. If no portfolio data exists, suggest they upload a CSV"""

    async def chat(self, user_message: str) -> dict:
        """
        Chat with the orchestrator. Returns a dict with:
        - response: The text response
        - tool_calls: List of tools that were called with their results
        """
        # Add user message to history
        self.conversation_history.append(HumanMessage(content=user_message))
        
        # --- CONTEXT INJECTION FROM PORTFOLIO ---
        from ..database import SessionLocal, Holding
        db = SessionLocal()
        portfolio_context = ""
        try:
            holdings = db.query(Holding).all()
            if holdings:
                total_val = sum(h.current_value or 0 for h in holdings)
                # Group by ticker to get unique list
                unique_tickers = list(set([h.ticker for h in holdings]))
                # Top holdings for display
                top_holdings = sorted(holdings, key=lambda h: h.current_value or 0, reverse=True)[:5]
                holding_str = ", ".join([f"{h.ticker} (${(h.current_value or 0):.0f})" for h in top_holdings])
                
                portfolio_context = (
                    f"\n\nUSER PORTFOLIO CONTEXT:\n"
                    f"Total Value: ${total_val:,.2f}\n"
                    f"Top Holdings: {holding_str}\n"
                    f"All Owned Tickers: {', '.join(unique_tickers)}\n"
                    f"Cash: $5,000 (Assumed)\n"
                    f"Use this to provide personalized advice (e.g., 'Since you own AAPL...')."
                )
        except Exception as e:
            print(f"Error fetching context: {e}")
        finally:
            db.close()
            
        # Build messages with system prompt + Context
        messages = [SystemMessage(content=self.system_prompt + portfolio_context)] + self.conversation_history
        
        tool_calls_made = []
        
        try:
            # First LLM call - may include tool calls
            response = await self.llm_with_tools.ainvoke(messages)
            
            # Check if tools were called
            if hasattr(response, 'tool_calls') and response.tool_calls:
                # Execute tools and gather results
                tool_results = []
                for tool_call in response.tool_calls:
                    tool_name = tool_call['name']
                    tool_args = tool_call.get('args', {})
                    
                    # Find and execute the tool
                    for t in ORCHESTRATOR_TOOLS:
                        if t.name == tool_name:
                            result = t.invoke(tool_args)
                            tool_results.append({
                                "tool": tool_name,
                                "result": result
                            })
                            # Track for frontend display
                            tool_calls_made.append({
                                "tool": tool_name,
                                "args": tool_args,
                                "result_preview": self._get_result_preview(tool_name, result)
                            })
                            break
                
                # Add tool results to context and get final response
                tool_context = f"\n\nTool Results:\n{tool_results}"
                messages.append(response)
                messages.append(HumanMessage(content=f"Here are the tool results: {tool_results}\n\nNow provide a helpful response to the user based on this data."))
                
                final_response = await self.llm.ainvoke(messages)
                response_text = final_response.content
            else:
                response_text = response.content
            
            # Add response to history
            self.conversation_history.append(AIMessage(content=response_text))
            
            return {
                "response": response_text,
                "tool_calls": tool_calls_made
            }
            
        except Exception as e:
            error_msg = f"I apologize, but I encountered an issue: {str(e)}"
            self.conversation_history.append(AIMessage(content=error_msg))
            return {
                "response": error_msg,
                "tool_calls": tool_calls_made
            }
    
    def _get_result_preview(self, tool_name: str, result) -> str:
        """Generate a user-friendly preview of tool results."""
        if isinstance(result, dict):
            if "error" in result:
                return f"Error: {result['error']}"
            if tool_name == "get_portfolio_summary":
                total = result.get("total_value", 0)
                gain = result.get("total_gain_loss", 0)
                return f"Portfolio: ${total:,.2f} ({'+' if gain >= 0 else ''}{gain:,.2f})"
            if tool_name == "google_search":
                return result.get("answer", "")[:100] + "..."
        if isinstance(result, list):
            return f"Found {len(result)} items"
        return str(result)[:100]
    
    def clear_history(self):
        """Clear conversation history for a fresh start."""
        self.conversation_history = []
