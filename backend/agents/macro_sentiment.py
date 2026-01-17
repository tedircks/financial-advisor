import yfinance as yf
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from pydantic import BaseModel, Field
from typing import List

class MacroAssessment(BaseModel):
    condition: str = Field(..., description="BULL, BEAR, or CHOPPY")
    sector_bias: str = Field(..., description="e.g. Overweight Tech, Defensive, etc.")
    recommended_sectors: List[str] = Field(..., description="List of top 3 specific sectors to buy (e.g. ['Technology', 'Healthcare'])")
    summary: str = Field(..., description="Brief explanation of the macro environment")

from ..config import MODEL_NAME
from ..services.fmp_service import FMPService
from ..services.search_service import SearchService

class MacroSentimentAgent:
    def __init__(self, model_name=MODEL_NAME):
        self.llm = ChatGoogleGenerativeAI(model=model_name, temperature=0.3)
        self.parser = JsonOutputParser(pydantic_object=MacroAssessment)
        self.fmp_service = FMPService()
        self.search = SearchService()

    def analyze_macro(self) -> dict:
        try:
            # 1. Fetch Data (Try FMP, Fallback to yfinance proxy)
            market_data = {}
            try:
                # Try to get market risk premium or sector performance (mocking this with proxy for now as FMP can be tricky)
                # Ideally we check FMP 'sector-performance' endpoint if available
                pass 
            except:
                pass
                
            # Fallback/Standard: Use Market Proxies
            tickers = ["^VIX", "^TNX", "^GSPC"]
            data = yf.download(tickers, period="1mo", interval="1d", progress=False)
            
            # Simple Trend Extraction
            current_vix = data['Close']['^VIX'].iloc[-1]
            current_yield = data['Close']['^TNX'].iloc[-1]
            spy_trend = data['Close']['^GSPC'].iloc[-1] / data['Close']['^GSPC'].iloc[0] - 1
            
            market_data = {
                "VIX": round(float(current_vix), 2),
                "10Y_Yield": round(float(current_yield), 2),
                "SP500_1Mo_Return": f"{round(float(spy_trend)*100, 2)}%"
            }

            # 2. Qualitative Macro Context (Search)
            macro_news = ""
            try:
                res = self.search.search("current global macro market sentiment inflation fed rate economic outlook")
                macro_news = res.get("answer", "No macro news found.")
            except Exception as e:
                print(f"Macro Search failed: {e}")

            # 3. Reasoning with LLM
            prompt = PromptTemplate(
                template="""
                You are a Global Macro Strategist. Analyze the current market proxies and news to determine the regime.
                
                Market Proxies (Technical):
                - VIX (Fear Gauge): {vix} (High > 20, Low < 15)
                - 10-Year Treasury Yield: {yield_rate}%
                - S&P 500 1-Month Trend: {trend}
                
                Macro News (Fundamental):
                {macro_news}
                
                Based on this, determine if the market is Bullish, Bearish, or Choppy.
                Suggest a sector bias (e.g. "Defensive" if bearish, "Growth" if bullish) and top 3 sectors.
                
                {format_instructions}
                """,
                input_variables=["vix", "yield_rate", "trend", "macro_news"],
                partial_variables={"format_instructions": self.parser.get_format_instructions()}
            )
            
            chain = prompt.pipe(self.llm).pipe(self.parser)
            result = chain.invoke({
                "vix": market_data["VIX"],
                "yield_rate": market_data["10Y_Yield"],
                "trend": market_data["SP500_1Mo_Return"],
                "macro_news": macro_news
            })
            
            return result
            
        except Exception as e:
            return {"error": str(e)}

if __name__ == "__main__":
    agent = MacroSentimentAgent()
    print(agent.analyze_macro())
