from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import Dict, Any

from ..config import MODEL_NAME
from ..services.fmp_service import FMPService

class AnalystSignal(BaseModel):
    signal: str = Field(..., description="BUY, SELL, or HOLD")
    conviction: int = Field(..., description="Confidence level 1-10")
    investment_thesis: str = Field(..., description="Core argument for the investment")
    key_risks: str = Field(..., description="Primary downsides to watch")
    target_price: float = Field(..., description="Estimated intrinsic value")

class InvestmentAnalyst:
    def __init__(self, model_name=MODEL_NAME):
        self.llm = ChatGoogleGenerativeAI(model=model_name, temperature=0.2)
        self.parser = JsonOutputParser(pydantic_object=AnalystSignal)
        self.fmp_service = FMPService()

    def analyze_ticker(self, ticker: str) -> dict:
        print(f"Analyst: Gathering intelligence on {ticker}...")
        
        # --- STRATEGY A: FMP "Hedge Fund" Dossier ---
        try:
            dossier = self.fmp_service.get_full_dossier(ticker)
            
            # 2. Fetch Soft Data (Search)
            search_summary = ""
            try:
                 res = self.search.search(f"{ticker} stock investment thesis risks and recent news")
                 search_summary = res.get("answer", "No search results.")
            except Exception as e:
                 print(f"Search failed: {e}")

            if dossier.get("profile"):
                # ... (Existing FMP Prompt Logic) ...
                prompt = PromptTemplate(
                    template="""
                    You are a Senior Hedge Fund Analyst at a top-tier firm. Your job is to generate alpha.
                    Analyze the following proprietary data dossier for {ticker}.
                    
                    Look for:
                    - Asymmetric risk/reward scenarios.
                    - Disconnects between price and value (Growth vs PE).
                    - Insider conviction (check insider_trades for cluster buying).
                    - Catalyst events in news.
                    
                    DATA DOSSIER:
                    {dossier}
                    
                    WEB RESEARCH (News & Sentiment):
                    {web_research}
                    
                    Synthesize this into a professional investment memo.
                    Your recommendation (BUY/SELL/HOLD) must be backed by data, not generic statements.
                    
                    {format_instructions}
                    """,
                    input_variables=["ticker", "dossier", "web_research"],
                    partial_variables={"format_instructions": self.parser.get_format_instructions()}
                )
                chain = prompt.pipe(self.llm).pipe(self.parser)
                return chain.invoke({
                    "ticker": ticker, 
                    "dossier": str(dossier),
                    "web_research": search_summary
                })
        except Exception as e:
            print(f"FMP Analysis failed: {e}. Falling back to standard data.")

        # --- STRATEGY B: yfinance Fallback ---
        try:
            import yfinance as yf
            stock = yf.Ticker(ticker)
            info = stock.info
            data = {
                "ticker": ticker,
                "current_price": info.get("currentPrice"),
                "pe_ratio": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "peg_ratio": info.get("pegRatio"),
                "revenue_growth": info.get("revenueGrowth"),
                "free_cash_flow": info.get("freeCashflow"),
                "sector": info.get("sector"),
                "industry": info.get("industry")
            }
            
            prompt = PromptTemplate(
                template="""
                You are a senior Value Investor. Analyze the following stock data for {ticker}.
                
                Data:
                {data}
                
                Determine if this stock is undervalued, overvalued, or fairly valued.
                Provide a recommendation (BUY, SELL, HOLD) and a conviction score (1-10).
                
                {format_instructions}
                """,
                input_variables=["ticker", "data"],
                partial_variables={"format_instructions": self.parser.get_format_instructions()}
            )
            chain = prompt.pipe(self.llm).pipe(self.parser)
            return chain.invoke({"ticker": ticker, "data": str(data)})
            
        except Exception as e:
            return {"error": f"Analysis failed completely: {str(e)}"}

    def generate_sector_picks(self, sector: str) -> dict:
        """
        Identify the best stock to buy in a given sector.
        Since we can't scan the whole market, we check a pre-defined 'Watchlist' of leaders.
        """
        print(f"Analyst: Scouting top picks for {sector}...")
        
        # Pre-defined sector leaders (MVP)
        sector_map = {
            "Technology": ["NVDA", "MSFT", "PLTR", "AMD"],
            "Healthcare": ["UNH", "LLY", "ISRG", "PFE"],
            "Financials": ["JPM", "V", "MA", "GS"],
            "Consumer Cyclical": ["AMZN", "TSLA", "HD"],
            "Consumer Defensive": ["PG", "COST", "KO"],
            "Energy": ["XOM", "CVX", "SLB"],
            "Utilities": ["NEE", "DUK"],
            "Industrial": ["CAT", "HON", "GE"],
            "Real Estate": ["PLD", "AMT"]
        }
        
        candidates = sector_map.get(sector, ["SPY"]) 
        best_pick = None
        best_score = 0
        
        # Quick scan (simplified for speed)
        for ticker in candidates:
            # Re-use analyze_ticker but just get conviction
            analysis = self.analyze_ticker(ticker)
            if "error" in analysis:
                continue
                
            conviction = analysis.get("conviction", 0)
            if conviction > best_score:
                best_score = conviction
                best_pick = {
                    "ticker": ticker,
                    "analysis": analysis
                }
        
        return best_pick or {"error": f"No good picks found in {sector}"}

if __name__ == "__main__":
    # Test
    agent = InvestmentAnalyst()
    print(agent.analyze_ticker("AAPL"))
