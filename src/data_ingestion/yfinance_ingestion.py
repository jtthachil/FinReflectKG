"""
YFinance data ingestion module
"""

import yfinance as yf
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import asyncio
from loguru import logger

from .base import DataIngestionBase
from src.models.entities import FinancialEntity, EntityType, Company, Stock
from src.models.relationships import GenericRelationship, RelationshipType


class YFinanceIngestion(DataIngestionBase):
    """YFinance data ingestion"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.connected = False
        self.session = None
    
    async def connect(self) -> bool:
        """Connect to YFinance"""
        try:
            # YFinance doesn't require explicit connection
            self.connected = True
            logger.info("YFinance connection established")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to YFinance: {e}")
            return False
    
    async def disconnect(self) -> bool:
        """Disconnect from YFinance"""
        self.connected = False
        logger.info("YFinance connection closed")
        return True
    
    async def get_entities(self, filters: Optional[Dict[str, Any]] = None) -> List[FinancialEntity]:
        """Get entities from YFinance"""
        entities = []
        
        try:
            # Get symbols from config or filters
            symbols = filters.get('symbols', []) if filters else []
            if not symbols:
                # Default symbols for testing
                symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
            
            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info
                    
                    # Create company entity
                    company = Company(
                        id=info.get('symbol', symbol),
                        name=info.get('longName', info.get('shortName', symbol)),
                        ticker=symbol,
                        sector=info.get('sector'),
                        industry=info.get('industry'),
                        country=info.get('country'),
                        market_cap=info.get('marketCap'),
                        employees=info.get('fullTimeEmployees'),
                        website=info.get('website'),
                        description=info.get('longBusinessSummary')
                    )
                    
                    entities.append(FinancialEntity(
                        id=company.id,
                        type=EntityType.COMPANY,
                        name=company.name,
                        symbol=company.ticker,
                        properties=company.dict()
                    ))
                    
                    # Create stock entity
                    stock = Stock(
                        id=f"{symbol}_stock",
                        symbol=symbol,
                        company_id=company.id,
                        exchange=info.get('exchange'),
                        currency=info.get('currency'),
                        shares_outstanding=info.get('sharesOutstanding'),
                        beta=info.get('beta'),
                        pe_ratio=info.get('trailingPE'),
                        pb_ratio=info.get('priceToBook'),
                        dividend_yield=info.get('dividendYield')
                    )
                    
                    entities.append(FinancialEntity(
                        id=stock.id,
                        type=EntityType.STOCK,
                        name=f"{company.name} Stock",
                        symbol=stock.symbol,
                        properties=stock.dict()
                    ))
                    
                except Exception as e:
                    logger.warning(f"Failed to get data for symbol {symbol}: {e}")
                    continue
            
            logger.info(f"Retrieved {len(entities)} entities from YFinance")
            return entities
            
        except Exception as e:
            logger.error(f"Error getting entities from YFinance: {e}")
            return []
    
    async def get_relationships(self, filters: Optional[Dict[str, Any]] = None) -> List[GenericRelationship]:
        """Get relationships from YFinance"""
        relationships = []
        
        try:
            symbols = filters.get('symbols', []) if filters else []
            if not symbols:
                symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
            
            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    
                    # Company owns stock relationship
                    company_id = symbol
                    stock_id = f"{symbol}_stock"
                    
                    rel = GenericRelationship(
                        id=f"{company_id}_issues_{stock_id}",
                        source_id=company_id,
                        target_id=stock_id,
                        relationship_type=RelationshipType.ISSUES,
                        properties={
                            "source": "yfinance",
                            "symbol": symbol
                        }
                    )
                    relationships.append(rel)
                    
                    # Get institutional holders
                    try:
                        holders = ticker.institutional_holders
                        if holders is not None and not holders.empty:
                            for _, holder in holders.iterrows():
                                holder_id = f"institution_{holder['Holder']}"
                                
                                rel = GenericRelationship(
                                    id=f"{holder_id}_holds_{stock_id}",
                                    source_id=holder_id,
                                    target_id=stock_id,
                                    relationship_type=RelationshipType.HOLDS,
                                    properties={
                                        "shares": holder['Shares'],
                                        "value": holder['Value'],
                                        "percentage": holder['% Out'],
                                        "source": "yfinance"
                                    }
                                )
                                relationships.append(rel)
                    except Exception as e:
                        logger.debug(f"Could not get institutional holders for {symbol}: {e}")
                    
                except Exception as e:
                    logger.warning(f"Failed to get relationships for symbol {symbol}: {e}")
                    continue
            
            logger.info(f"Retrieved {len(relationships)} relationships from YFinance")
            return relationships
            
        except Exception as e:
            logger.error(f"Error getting relationships from YFinance: {e}")
            return []
    
    async def get_historical_data(self, entity_id: str, start_date: datetime, 
                                end_date: datetime) -> pd.DataFrame:
        """Get historical data for an entity"""
        try:
            # Extract symbol from entity_id
            if entity_id.endswith('_stock'):
                symbol = entity_id.replace('_stock', '')
            else:
                symbol = entity_id
            
            ticker = yf.Ticker(symbol)
            
            # Get historical data
            hist = ticker.history(
                start=start_date,
                end=end_date,
                interval='1d'
            )
            
            if hist.empty:
                logger.warning(f"No historical data found for {symbol}")
                return pd.DataFrame()
            
            # Reset index to make date a column
            hist = hist.reset_index()
            
            logger.info(f"Retrieved {len(hist)} historical records for {symbol}")
            return hist
            
        except Exception as e:
            logger.error(f"Error getting historical data for {entity_id}: {e}")
            return pd.DataFrame()
    
    async def get_market_data(self, symbols: List[str]) -> Dict[str, Any]:
        """Get current market data for symbols"""
        market_data = {}
        
        try:
            for symbol in symbols:
                try:
                    ticker = yf.Ticker(symbol)
                    info = ticker.info
                    
                    market_data[symbol] = {
                        'price': info.get('currentPrice'),
                        'volume': info.get('volume'),
                        'market_cap': info.get('marketCap'),
                        'pe_ratio': info.get('trailingPE'),
                        'dividend_yield': info.get('dividendYield'),
                        'beta': info.get('beta'),
                        'currency': info.get('currency'),
                        'exchange': info.get('exchange'),
                        'timestamp': datetime.utcnow().isoformat()
                    }
                    
                except Exception as e:
                    logger.warning(f"Failed to get market data for {symbol}: {e}")
                    continue
            
            return market_data
            
        except Exception as e:
            logger.error(f"Error getting market data: {e}")
            return {}
    
    async def search_symbols(self, query: str) -> List[Dict[str, Any]]:
        """Search for symbols matching query"""
        try:
            # YFinance doesn't have a direct search API, so we'll use a simple approach
            # In a real implementation, you might want to use a different service
            results = []
            
            # Common symbols that might match
            common_symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX']
            
            for symbol in common_symbols:
                if query.upper() in symbol.upper():
                    try:
                        ticker = yf.Ticker(symbol)
                        info = ticker.info
                        
                        results.append({
                            'symbol': symbol,
                            'name': info.get('longName', info.get('shortName', symbol)),
                            'exchange': info.get('exchange'),
                            'type': info.get('quoteType', 'EQUITY')
                        })
                    except:
                        continue
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching symbols: {e}")
            return []
