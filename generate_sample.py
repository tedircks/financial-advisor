import pandas as pd
import random

data = {
    "Symbol": ["AAPL", "GOOGL", "MSFT", "TSLA", "AMZN", "NVDA", "JPM", "XOM"],
    "Quantity": [50, 20, 30, 100, 40, 15, 60, 80],
    "Cost Basis": [120.50, 2500.00, 280.00, 250.00, 145.00, 400.00, 130.00, 105.00],
    "Account": ["Brokerage" for _ in range(8)]
}

df = pd.DataFrame(data)
df.to_excel("sample_portfolio.xlsx", index=False)
print("sample_portfolio.xlsx created.")
