from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime

SQLALCHEMY_DATABASE_URL = "sqlite:///./financial_advisor.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    holdings = relationship("Holding", back_populates="portfolio")

class Holding(Base):
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"))
    ticker = Column(String, index=True)
    quantity = Column(Float)
    avg_cost = Column(Float)
    current_price = Column(Float, nullable=True)
    sector = Column(String, nullable=True) # Keeping for backward compatibility if needed, but CSV 'Type' maps to asset_type
    
    # New columns for full CSV mapping
    account_name = Column(String, nullable=True)
    description = Column(String, nullable=True)
    last_price_change = Column(Float, nullable=True)
    current_value = Column(Float, nullable=True)
    today_gain_loss_dollar = Column(Float, nullable=True)
    today_gain_loss_percent = Column(Float, nullable=True)
    total_gain_loss_dollar = Column(Float, nullable=True)
    total_gain_loss_percent = Column(Float, nullable=True)
    percent_of_account = Column(Float, nullable=True)
    cost_basis_total = Column(Float, nullable=True)
    asset_type = Column(String, nullable=True) # Maps to 'Type' in CSV

    portfolio = relationship("Portfolio", back_populates="holdings")


class ChatSession(Base):
    __tablename__ = "chat_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    messages = relationship("ChatMessage", back_populates="session", order_by="ChatMessage.created_at")


class ChatMessage(Base):
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id"))
    role = Column(String)  # 'user' or 'assistant'
    content = Column(String)
    tool_calls = Column(String, nullable=True)  # JSON string of tool calls
    created_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("ChatSession", back_populates="messages")


class ETFHolding(Base):
    """Cache for ETF underlying holdings from FMP API"""
    __tablename__ = "etf_holdings"
    
    id = Column(Integer, primary_key=True, index=True)
    etf_ticker = Column(String, index=True)  # e.g., "VTI"
    holding_ticker = Column(String, index=True)  # e.g., "AAPL"
    holding_name = Column(String, nullable=True)  # e.g., "Apple Inc."
    weight = Column(Float)  # e.g., 0.068 for 6.8%
    last_updated = Column(DateTime, default=datetime.utcnow)


class ETFSectorWeight(Base):
    """Cache for ETF sector weightings from FMP API"""
    __tablename__ = "etf_sector_weights"
    
    id = Column(Integer, primary_key=True, index=True)
    etf_ticker = Column(String, index=True)  # e.g., "VTI"
    sector = Column(String)  # e.g., "Technology"
    weight = Column(Float)  # e.g., 0.28 for 28%
    last_updated = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)
