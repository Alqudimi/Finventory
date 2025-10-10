from sqlalchemy import Column, Integer, String, Float, DateTime, Enum as SQLEnum
from datetime import datetime
import enum
from backend.utils.database import Base

class AssetStatus(str, enum.Enum):
    ACTIVE = "active"
    DISPOSED = "disposed"
    DEPRECIATED = "depreciated"
    MAINTENANCE = "maintenance"

class FixedAsset(Base):
    __tablename__ = "fixed_assets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    asset_tag = Column(String, unique=True, nullable=False)
    category = Column(String, nullable=False)
    purchase_date = Column(DateTime, nullable=False)
    purchase_price = Column(Float, nullable=False)
    current_value = Column(Float, nullable=False)
    depreciation_rate = Column(Float, default=0.0)  # Annual percentage
    useful_life_years = Column(Integer, default=1)
    salvage_value = Column(Float, default=0.0)
    status = Column(SQLEnum(AssetStatus), default=AssetStatus.ACTIVE)
    location = Column(String, nullable=True)
    description = Column(String, nullable=True)
    serial_number = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
