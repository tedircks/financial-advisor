
from backend.database import SessionLocal, Holding, Portfolio, init_db
from backend.main import get_holdings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Create a test DB
# Use an in-memory DB for testing logic without affecting real data
from backend.database import Base

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def setup_test_data(db):
    # Create portfolios
    p1 = Portfolio(name="Test Portfolio 1")
    p2 = Portfolio(name="Test Portfolio 2")
    db.add(p1)
    db.add(p2)
    db.commit()
    
    # Create holdings
    # Ticker AAPL in both
    h1 = Holding(
        portfolio_id=p1.id,
        ticker="AAPL",
        quantity=10.0,
        avg_cost=150.0,
        current_price=200.0,
        current_value=2000.0,
        total_gain_loss_dollar=500.0,
        total_gain_loss_percent=33.33,
        account_name="Account A"
    )
    h2 = Holding(
        portfolio_id=p2.id,
        ticker="AAPL",
        quantity=5.0,
        avg_cost=160.0,
        current_price=200.0,
        current_value=1000.0,
        total_gain_loss_dollar=200.0,
        total_gain_loss_percent=25.0,
        account_name="Account B"
    )
    
    # Ticker GOOGL in one
    h3 = Holding(
        portfolio_id=p1.id,
        ticker="GOOGL",
        quantity=5.0,
        avg_cost=1000.0,
        current_price=1200.0,
        current_value=6000.0,
        total_gain_loss_dollar=1000.0,
        total_gain_loss_percent=20.0,
        account_name="Account A"
    )
    
    db.add_all([h1, h2, h3])
    db.commit()

def test_aggregation():
    db = TestingSessionLocal()
    setup_test_data(db)
    
    # Test 'All' aggregation
    print("Testing 'All' aggregation...")
    results = get_holdings(account='All', db=db)
    
    for h in results:
        print(f"Ticker: {h['ticker']}")
        print(f"Quantity: {h['quantity']}")
        print(f"Avg Cost: {h['avg_cost']}")
        print(f"Current Value: {h['current_value']}")
        print(f"Total Gain/Loss ($): {h['total_gain_loss_dollar']}")
        print(f"Total Gain/Loss (%): {h['total_gain_loss_percent']}")
        print("-" * 20)
        
        if h['ticker'] == 'AAPL':
            # Verification logic
            assert h['quantity'] == 15.0
            # Weighted avg cost: ((10*150) + (5*160)) / 15 = (1500 + 800) / 15 = 2300 / 15 = 153.333
            assert abs(h['avg_cost'] - 153.333) < 0.1
            assert h['current_value'] == 3000.0
            assert h['total_gain_loss_dollar'] == 700.0
            # Weighted avg %: ((33.33 * 1500) + (25.0 * 800)) / 2300 
            # (49995 + 20000) / 2300 = 69995 / 2300 = 30.43
            print(f"Expected % for AAPL: ~30.43")

    
    print("Test passed!")
    db.close()

if __name__ == "__main__":
    test_aggregation()
