"""
Relationship models for financial knowledge graph
"""

from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class RelationshipType(str, Enum):
    """Types of financial relationships"""
    # Ownership relationships
    OWNS = "owns"
    ISSUES = "issues"
    HOLDS = "holds"
    
    # Trading relationships
    TRADES = "trades"
    CORRELATES_WITH = "correlates_with"
    COVERS = "covers"
    
    # Organizational relationships
    EMPLOYS = "employs"
    REPORTS_TO = "reports_to"
    SITS_ON_BOARD = "sits_on_board"
    
    # Financial relationships
    LENDS_TO = "lends_to"
    BORROWS_FROM = "borrows_from"
    INSURES = "insures"
    INVEST_IN = "invest_in"
    
    # Market relationships
    LISTED_ON = "listed_on"
    TRACKS = "tracks"
    COMPETES_WITH = "competes_with"
    SUPPLIES_TO = "supplies_to"
    
    # Geographic relationships
    LOCATED_IN = "located_in"
    OPERATES_IN = "operates_in"
    
    # Sector relationships
    BELONGS_TO_SECTOR = "belongs_to_sector"
    BELONGS_TO_INDUSTRY = "belongs_to_industry"


class OwnershipRelationship(BaseModel):
    """Ownership relationship model"""
    id: str = Field(..., description="Unique relationship identifier")
    source_id: str = Field(..., description="Source entity ID")
    target_id: str = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    ownership_percentage: Optional[float] = Field(None, description="Ownership percentage")
    shares_owned: Optional[int] = Field(None, description="Number of shares owned")
    value: Optional[float] = Field(None, description="Value of ownership")
    currency: Optional[str] = Field(None, description="Currency of value")
    start_date: Optional[datetime] = Field(None, description="Start date of ownership")
    end_date: Optional[datetime] = Field(None, description="End date of ownership")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class TradingRelationship(BaseModel):
    """Trading relationship model"""
    id: str = Field(..., description="Unique relationship identifier")
    source_id: str = Field(..., description="Source entity ID")
    target_id: str = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    volume: Optional[float] = Field(None, description="Trading volume")
    price: Optional[float] = Field(None, description="Trading price")
    currency: Optional[str] = Field(None, description="Trading currency")
    exchange: Optional[str] = Field(None, description="Exchange where trading occurs")
    correlation_coefficient: Optional[float] = Field(None, description="Correlation coefficient")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class OrganizationalRelationship(BaseModel):
    """Organizational relationship model"""
    id: str = Field(..., description="Unique relationship identifier")
    source_id: str = Field(..., description="Source entity ID")
    target_id: str = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    title: Optional[str] = Field(None, description="Job title or position")
    start_date: Optional[datetime] = Field(None, description="Start date")
    end_date: Optional[datetime] = Field(None, description="End date")
    is_current: bool = Field(True, description="Whether this is a current relationship")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class FinancialRelationship(BaseModel):
    """Financial relationship model"""
    id: str = Field(..., description="Unique relationship identifier")
    source_id: str = Field(..., description="Source entity ID")
    target_id: str = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    amount: Optional[float] = Field(None, description="Financial amount")
    currency: Optional[str] = Field(None, description="Currency")
    interest_rate: Optional[float] = Field(None, description="Interest rate")
    maturity_date: Optional[datetime] = Field(None, description="Maturity date")
    start_date: Optional[datetime] = Field(None, description="Start date")
    end_date: Optional[datetime] = Field(None, description="End date")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class MarketRelationship(BaseModel):
    """Market relationship model"""
    id: str = Field(..., description="Unique relationship identifier")
    source_id: str = Field(..., description="Source entity ID")
    target_id: str = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    exchange: Optional[str] = Field(None, description="Exchange")
    listing_date: Optional[datetime] = Field(None, description="Listing date")
    delisting_date: Optional[datetime] = Field(None, description="Delisting date")
    ticker: Optional[str] = Field(None, description="Ticker symbol")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class GeographicRelationship(BaseModel):
    """Geographic relationship model"""
    id: str = Field(..., description="Unique relationship identifier")
    source_id: str = Field(..., description="Source entity ID")
    target_id: str = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    country: Optional[str] = Field(None, description="Country")
    region: Optional[str] = Field(None, description="Region")
    city: Optional[str] = Field(None, description="City")
    address: Optional[str] = Field(None, description="Address")
    latitude: Optional[float] = Field(None, description="Latitude")
    longitude: Optional[float] = Field(None, description="Longitude")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class SectorRelationship(BaseModel):
    """Sector relationship model"""
    id: str = Field(..., description="Unique relationship identifier")
    source_id: str = Field(..., description="Source entity ID")
    target_id: str = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    sector: Optional[str] = Field(None, description="Sector")
    industry: Optional[str] = Field(None, description="Industry")
    subsector: Optional[str] = Field(None, description="Subsector")
    classification_system: Optional[str] = Field(None, description="Classification system used")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class GenericRelationship(BaseModel):
    """Generic relationship model for flexible relationship types"""
    id: str = Field(..., description="Unique relationship identifier")
    source_id: str = Field(..., description="Source entity ID")
    target_id: str = Field(..., description="Target entity ID")
    relationship_type: RelationshipType = Field(..., description="Type of relationship")
    properties: Dict[str, Any] = Field(default_factory=dict, description="Additional properties")
    weight: Optional[float] = Field(None, description="Relationship weight")
    confidence: Optional[float] = Field(None, description="Confidence score")
    source: Optional[str] = Field(None, description="Source of relationship data")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
