"""
Alpha Vantage data ingestion module
"""

import aiohttp
import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import asyncio
from loguru import logger

from .base import DataIngestionBase
from src.models.entities import FinancialEntity, EntityType, Company, Stock
from src.models.relationships import GenericRelationship, RelationshipType
from src.utils.config import get_settings


class AlphaVantageIngestion(DataIngestionBase):
    """Alpha Vantage data ingestion"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.settings = get_settings()
        self.api_key = self.settings.alpha_vantage_api_key
        self.base_url = "https://www.alphavantage.co/query"
        self.session = None
        
        if not self.api_key:
            logger.warning("Alpha Vantage API key not configured")
    
    async def connect(self) -> bool:
        """Connect to Alpha Vantage"""
        try:
            if not self.api_key:
                logger.error("Alpha Vantage API key not configured")
                return False
            
            self.session = aiohttp.ClientSession()
            logger.info("Alpha Vantage connection established")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Alpha Vantage: {e}")
            return False
    
    async def disconnect(self) -> bool:
        """Disconnect from Alpha Vantage"""
        try:
            if self.session:
                await self.session.close()
            logger.info("Alpha Vantage connection closed")
            return True
        except Exception as e:
            logger.error(f"Error disconnecting from Alpha Vantage: {e}")
            return False
    
    async def get_entities(self, filters: Optional[Dict[str, Any]] = None) -> List[FinancialEntity]:
        """Get entities from Alpha Vantage"""
        entities = []
        
        try:
            symbols = filters.get('symbols', []) if filters else []
            if not symbols:
                symbols = ['AAPL', 'GOOGL', 'MSFT']
            
            for symbol in symbols:
                try:
                    # Get company overview
                    company_data = await self._get_company_overview(symbol)
                    if company_data:
                        # Create company entity
                        company = Company(
                            id=symbol,
                            name=company_data.get('Name', symbol),
                            ticker=symbol,
                            sector=company_data.get('Sector'),
                            industry=company_data.get('Industry'),
                            country=company_data.get('Country'),
                            market_cap=float(company_data.get('MarketCapitalization', 0)),
                            employees=int(company_data.get('FullTimeEmployees', 0)),
                            description=company_data.get('Description')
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
                            exchange=company_data.get('Exchange'),
                            currency=company_data.get('Currency'),
                            shares_outstanding=int(company_data.get('SharesOutstanding', 0)),
                            pe_ratio=float(company_data.get('PERatio', 0)),
                            pb_ratio=float(company_data.get('PriceToBookRatio', 0)),
                            dividend_yield=float(company_data.get('DividendYield', 0))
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
            
            logger.info(f"Retrieved {len(entities)} entities from Alpha Vantage")
            return entities
            
        except Exception as e:
            logger.error(f"Error getting entities from Alpha Vantage: {e}")
            return []
    
    async def get_relationships(self, filters: Optional[Dict[str, Any]] = None) -> List[GenericRelationship]:
        """Get relationships from Alpha Vantage"""
        relationships = []
        
        try:
            symbols = filters.get('symbols', []) if filters else []
            if not symbols:
                symbols = ['AAPL', 'GOOGL', 'MSFT']
            
            for symbol in symbols:
                try:
                    # Company issues stock relationship
                    company_id = symbol
                    stock_id = f"{symbol}_stock"
                    
                    rel = GenericRelationship(
                        id=f"{company_id}_issues_{stock_id}",
                        source_id=company_id,
                        target_id=stock_id,
                        relationship_type=RelationshipType.ISSUES,
                        properties={
                            "source": "alpha_vantage",
                            "symbol": symbol
                        }
                    )
                    relationships.append(rel)
                    
                except Exception as e:
                    logger.warning(f"Failed to get relationships for symbol {symbol}: {e}")
                    continue
            
            logger.info(f"Retrieved {len(relationships)} relationships from Alpha Vantage")
            return relationships
            
        except Exception as e:
            logger.error(f"Error getting relationships from Alpha Vantage: {e}")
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
            
            # Get daily time series
            data = await self._get_daily_time_series(symbol)
            
            if data is None or data.empty:
                logger.warning(f"No historical data found for {symbol}")
                return pd.DataFrame()
            
            # Filter by date range
            data['date'] = pd.to_datetime(data.index)
            filtered_data = data[
                (data['date'] >= start_date) & 
                (data['date'] <= end_date)
            ]
            
            logger.info(f"Retrieved {len(filtered_data)} historical records for {symbol}")
            return filtered_data
            
        except Exception as e:
            logger.error(f"Error getting historical data for {entity_id}: {e}")
            return pd.DataFrame()
    
    async def _get_company_overview(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get company overview from Alpha Vantage"""
        try:
            params = {
                'function': 'OVERVIEW',
                'symbol': symbol,
                'apikey': self.api_key
            }
            
            async with self.session.get(self.base_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    if 'Error Message' not in data:
                        return data
                    else:
                        logger.warning(f"API error for {symbol}: {data.get('Error Message')}")
                        return None
                else:
                    logger.warning(f"HTTP {response.status} for {symbol}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting company overview for {symbol}: {e}")
            return None
    
    async def _get_daily_time_series(self, symbol: str) -> Optional[pd.DataFrame]:
        """Get daily time series from Alpha Vantage"""
        try:
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': symbol,
                'apikey': self.api_key,
                'outputsize': 'full'
            }
            
            async with self.session.get(self.base_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    if 'Error Message' not in data and 'Time Series (Daily)' in data:
                        time_series = data['Time Series (Daily)']
                        
                        # Convert to DataFrame
                        df = pd.DataFrame.from_dict(time_series, orient='index')
                        df.index = pd.to_datetime(df.index)
                        
                        # Convert string values to numeric
                        for col in df.columns:
                            df[col] = pd.to_numeric(df[col], errors='coerce')
                        
                        return df
                    else:
                        logger.warning(f"API error for {symbol}: {data.get('Error Message', 'Unknown error')}")
                        return None
                else:
                    logger.warning(f"HTTP {response.status} for {symbol}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error getting daily time series for {symbol}: {e}")
            return None
    
    async def get_market_data(self, symbols: List[str]) -> Dict[str, Any]:
        """Get current market data for symbols"""
        market_data = {}
        
        try:
            for symbol in symbols:
                try:
                    # Get quote endpoint
                    params = {
                        'function': 'GLOBAL_QUOTE',
                        'symbol': symbol,
                        'apikey': self.api_key
                    }
                    
                    async with self.session.get(self.base_url, params=params) as response:
                        if response.status == 200:
                            data = await response.json()
                            
                            if 'Global Quote' in data:
                                quote = data['Global Quote']
                                market_data[symbol] = {
                                    'price': float(quote.get('05. price', 0)),
                                    'volume': int(quote.get('06. volume', 0)),
                                    'change': float(quote.get('09. change', 0)),
                                    'change_percent': quote.get('10. change percent', '0%'),
                                    'timestamp': datetime.utcnow().isoformat()
                                }
                            else:
                                logger.warning(f"No quote data for {symbol}")
                                
                except Exception as e:
                    logger.warning(f"Failed to get market data for {symbol}: {e}")
                    continue
            
            return market_data
            
        except Exception as e:
            logger.error(f"Error getting market data: {e}")
            return {}
    
    async def search_symbols(self, query: str) -> List[Dict[str, Any]]:
        """Search for symbols in Alpha Vantage"""
        try:
            # Alpha Vantage doesn't have a direct search API
            # This is a simplified implementation
            results = []
            
            # Common symbols that might match
            common_symbols = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA', 'META', 'NVDA', 'NFLX']
            
            for symbol in common_symbols:
                if query.upper() in symbol.upper():
                    # Get basic info
                    company_data = await self._get_company_overview(symbol)
                    if company_data:
                        results.append({
                            'symbol': symbol,
                            'name': company_data.get('Name', symbol),
                            'exchange': company_data.get('Exchange'),
                            'type': 'EQUITY'
                        })
            
            return results
            
        except Exception as e:
            logger.error(f"Error searching symbols: {e}")
            return []
