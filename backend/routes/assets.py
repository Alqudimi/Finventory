from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from backend.models import FixedAsset, AssetStatus
from backend.services.schemas import FixedAssetCreate, FixedAssetResponse
from backend.utils.database import get_db
from backend.utils.auth import get_current_user
from backend.models.user import User

router = APIRouter(prefix="/api/assets", tags=["Fixed Assets"])

def calculate_depreciation(asset: FixedAsset) -> float:
    years_owned = (datetime.now() - asset.purchase_date).days / 365.25
    if years_owned >= asset.useful_life_years:
        return asset.salvage_value
    
    if asset.depreciation_rate > 0:
        annual_depreciation = asset.purchase_price * (asset.depreciation_rate / 100)
        total_depreciation = annual_depreciation * years_owned
        current_value = max(asset.purchase_price - total_depreciation, asset.salvage_value)
        return current_value
    
    return asset.purchase_price

@router.get("/", response_model=List[FixedAssetResponse])
def get_assets(
    skip: int = 0,
    limit: int = 100,
    status: AssetStatus = None,
    category: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(FixedAsset)
    
    if status:
        query = query.filter(FixedAsset.status == status)
    if category:
        query = query.filter(FixedAsset.category == category)
    
    assets = query.offset(skip).limit(limit).all()
    
    for asset in assets:
        asset.current_value = calculate_depreciation(asset)
    
    db.commit()
    return assets

@router.get("/{asset_id}", response_model=FixedAssetResponse)
def get_asset(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    asset = db.query(FixedAsset).filter(FixedAsset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    asset.current_value = calculate_depreciation(asset)
    db.commit()
    return asset

@router.post("/", response_model=FixedAssetResponse)
def create_asset(
    asset: FixedAssetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_asset = db.query(FixedAsset).filter(FixedAsset.asset_tag == asset.asset_tag).first()
    if db_asset:
        raise HTTPException(status_code=400, detail="Asset tag already exists")
    
    new_asset = FixedAsset(**asset.dict())
    new_asset.current_value = asset.purchase_price
    db.add(new_asset)
    db.commit()
    db.refresh(new_asset)
    return new_asset

@router.put("/{asset_id}", response_model=FixedAssetResponse)
def update_asset(
    asset_id: int,
    asset: FixedAssetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_asset = db.query(FixedAsset).filter(FixedAsset.id == asset_id).first()
    if not db_asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    for key, value in asset.dict().items():
        setattr(db_asset, key, value)
    
    db_asset.current_value = calculate_depreciation(db_asset)
    db.commit()
    db.refresh(db_asset)
    return db_asset

@router.put("/{asset_id}/status")
def update_asset_status(
    asset_id: int,
    status: AssetStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    asset = db.query(FixedAsset).filter(FixedAsset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    asset.status = status
    db.commit()
    return {"message": "Asset status updated successfully"}

@router.delete("/{asset_id}")
def delete_asset(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    asset = db.query(FixedAsset).filter(FixedAsset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    db.delete(asset)
    db.commit()
    return {"message": "Asset deleted successfully"}
