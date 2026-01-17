import pandas as pd
import sys

try:
    file_path = "Portfolio_Positions_Jan-16-2026 2.csv"
    print(f"Reading {file_path}...")
    df = pd.read_csv(file_path, index_col=False)
    print("Columns:", df.columns.tolist())
    print("First 2 rows:")
    print(df.head(2).to_string())
    
    print("\nChecking Account Name column:")
    if 'Account Name' in df.columns:
        print(df['Account Name'].unique())
    else:
        print("'Account Name' column NOT FOUND. Available:", df.columns)

except Exception as e:
    print(f"Error: {e}")
