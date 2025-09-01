"""
Entity models for financial knowledge graph
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class EntityType(str, Enum):
    """Types of financial entities"""
    COMPANY = "company"
    STOCK = "stock"
    BOND = "bond"
    CURRENCY = "currency"
    COMMODITY = "commodity"
    INDEX = "index"
    ETF = "etf"
    MUTUAL_FUND = "mutual_fund"
    OPTION = "option"
    FUTURE = "future"
    CRYPTO = "crypto"
    PERSON = "person"
    INSTITUTION = "institution"
    COUNTRY = "country"
    SECTOR = "sector"
    INDUSTRY = "industry"


class Company(BaseModel):
    """Company entity model"""
    id: str = Field(..., description="Unique company identifier")
    name: str = Field(..., description="Company name")
    ticker: Optional[str] = Field(None, description="Stock ticker symbol")
    isin: Optional[str] = Field(None, description="International Securities Identification Number")
    cusip: Optional[str] = Field(None, description="CUSIP identifier")
    sector: Optional[str] = Field(None, description="Business sector")
    industry: Optional[str] = Field(None, description="Industry classification")
    country: Optional[str] = Field(None, description="Country of incorporation")
    market_cap: Optional[float] = Field(None, description="Market capitalization")
    employees: Optional[int] = Field(None, description="Number of employees")
    founded_year: Optional[int] = Field(None, description="Year founded")
    website: Optional[str] = Field(None, description="Company website")
    description: Optional[str] = Field(None, description="Company description")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class Stock(BaseModel):
    """Stock entity model"""
    id: str = Field(..., description="Unique stock identifier")
    symbol: str = Field(..., description="Stock symbol")
    company_id: str = Field(..., description="Reference to company")
    exchange: Optional[str] = Field(None, description="Stock exchange")
    currency: Optional[str] = Field(None, description="Trading currency")
    shares_outstanding: Optional[int] = Field(None, description="Shares outstanding")
    float_shares: Optional[int] = Field(None, description="Float shares")
    short_ratio: Optional[float] = Field(None, description="Short ratio")
    beta: Optional[float] = Field(None, description="Beta coefficient")
    pe_ratio: Optional[float] = Field(None, description="Price-to-earnings ratio")
    pb_ratio: Optional[float] = Field(None, description="Price-to-book ratio")
    dividend_yield: Optional[float] = Field(None, description="Dividend yield")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Bond(BaseModel):
    """Bond entity model"""
    id: str = Field(..., description="Unique bond identifier")
    isin: str = Field(..., description="International Securities Identification Number")
    issuer_id: str = Field(..., description="Reference to issuer")
    coupon_rate: Optional[float] = Field(None, description="Coupon rate")
    maturity_date: Optional[datetime] = Field(None, description="Maturity date")
    face_value: Optional[float] = Field(None, description="Face value")
    currency: Optional[str] = Field(None, description="Currency")
    credit_rating: Optional[str] = Field(None, description="Credit rating")
    bond_type: Optional[str] = Field(None, description="Type of bond")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Currency(BaseModel):
    """Currency entity model"""
    id: str = Field(..., description="Unique currency identifier")
    code: str = Field(..., description="Currency code (e.g., USD, EUR)")
    name: str = Field(..., description="Currency name")
    symbol: Optional[str] = Field(None, description="Currency symbol")
    country: Optional[str] = Field(None, description="Country of origin")
    is_crypto: bool = Field(False, description="Whether it's a cryptocurrency")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Commodity(BaseModel):
    """Commodity entity model"""
    id: str = Field(..., description="Unique commodity identifier")
    name: str = Field(..., description="Commodity name")
    symbol: str = Field(..., description="Commodity symbol")
    category: Optional[str] = Field(None, description="Commodity category")
    unit: Optional[str] = Field(None, description="Trading unit")
    exchange: Optional[str] = Field(None, description="Primary exchange")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Index(BaseModel):
    """Market index entity model"""
    id: str = Field(..., description="Unique index identifier")
    name: str = Field(..., description="Index name")
    symbol: str = Field(..., description="Index symbol")
    exchange: Optional[str] = Field(None, description="Exchange")
    description: Optional[str] = Field(None, description="Index description")
    methodology: Optional[str] = Field(None, description="Index methodology")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ETF(BaseModel):
    """ETF entity model"""
    id: str = Field(..., description="Unique ETF identifier")
    name: str = Field(..., description="ETF name")
    symbol: str = Field(..., description="ETF symbol")
    issuer_id: str = Field(..., description="Reference to issuer")
    expense_ratio: Optional[float] = Field(None, description="Expense ratio")
    aum: Optional[float] = Field(None, description="Assets under management")
    tracking_index: Optional[str] = Field(None, description="Tracking index")
    asset_class: Optional[str] = Field(None, description="Asset class")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Person(BaseModel):
    """Person entity model"""
    id: str = Field(..., description="Unique person identifier")
    name: str = Field(..., description="Person name")
    title: Optional[str] = Field(None, description="Job title")
    company_id: Optional[str] = Field(None, description="Reference to company")
    bio: Optional[str] = Field(None, description="Biography")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Institution(BaseModel):
    """Financial institution entity model"""
    id: str = Field(..., description="Unique institution identifier")
    name: str = Field(..., description="Institution name")
    type: Optional[str] = Field(None, description="Institution type")
    country: Optional[str] = Field(None, description="Country")
    assets: Optional[float] = Field(None, description="Total assets")
    created_at: datetime = Field(default_factory=datetime.utcnow)


class FinancialEntity(BaseModel):
    """Generic financial entity model"""
    id: str = Field(..., description="Unique entity identifier")
    type: EntityType = Field(..., description="Entity type")
    name: str = Field(..., description="Entity name")
    symbol: Optional[str] = Field(None, description="Symbol/ticker")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Additional properties")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
