from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime
from backend.utils.database import Base

class TaxRate(Base):
    __tablename__ = "tax_rates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    code = Column(String, unique=True, nullable=False)
    rate = Column(Float, nullable=False)  # Percentage
    description = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_compound = Column(Boolean, default=False)  # For compound taxes
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
