"""
CSV data ingestion module
"""

import pandas as pd
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
from loguru import logger

from .base import DataIngestionBase
from src.models.entities import FinancialEntity, EntityType, Company, Stock, Person, Institution
from src.models.relationships import GenericRelationship, RelationshipType


class CSVIngestion(DataIngestionBase):
    """CSV data ingestion"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.file_path = config.get('file_path')
        self.entity_type = config.get('entity_type', 'company')
        self.delimiter = config.get('delimiter', ',')
        self.encoding = config.get('encoding', 'utf-8')
    
    async def connect(self) -> bool:
        """Connect to CSV file"""
        try:
            # Check if file exists
            import os
            if not os.path.exists(self.file_path):
                logger.error(f"CSV file not found: {self.file_path}")
                return False
            
            logger.info(f"CSV file connection established: {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to CSV file: {e}")
            return False
    
    async def disconnect(self) -> bool:
        """Disconnect from CSV file"""
        try:
            logger.info("CSV file connection closed")
            return True
        except Exception as e:
            logger.error(f"Error disconnecting from CSV file: {e}")
            return False
    
    async def get_entities(self, filters: Optional[Dict[str, Any]] = None) -> List[FinancialEntity]:
        """Get entities from CSV file"""
        entities = []
        
        try:
            # Read CSV file
            df = pd.read_csv(self.file_path, delimiter=self.delimiter, encoding=self.encoding)
            
            # Apply filters if provided
            if filters:
                for column, value in filters.items():
                    if column in df.columns:
                        df = df[df[column] == value]
            
            # Process each row based on entity type
            for _, row in df.iterrows():
                try:
                    entity = await self._create_entity_from_row(row)
                    if entity:
                        entities.append(entity)
                except Exception as e:
                    logger.warning(f"Failed to process row: {e}")
                    continue
            
            logger.info(f"Retrieved {len(entities)} entities from CSV")
            return entities
            
        except Exception as e:
            logger.error(f"Error getting entities from CSV: {e}")
            return []
    
    async def get_relationships(self, filters: Optional[Dict[str, Any]] = None) -> List[GenericRelationship]:
        """Get relationships from CSV file"""
        relationships = []
        
        try:
            # Read CSV file
            df = pd.read_csv(self.file_path, delimiter=self.delimiter, encoding=self.encoding)
            
            # Apply filters if provided
            if filters:
                for column, value in filters.items():
                    if column in df.columns:
                        df = df[df[column] == value]
            
            # Look for relationship columns
            relationship_columns = [col for col in df.columns if 'relationship' in col.lower() or 'relates_to' in col.lower()]
            
            if relationship_columns:
                for _, row in df.iterrows():
                    try:
                        rel = await self._create_relationship_from_row(row, relationship_columns)
                        if rel:
                            relationships.append(rel)
                    except Exception as e:
                        logger.warning(f"Failed to process relationship row: {e}")
                        continue
            
            logger.info(f"Retrieved {len(relationships)} relationships from CSV")
            return relationships
            
        except Exception as e:
            logger.error(f"Error getting relationships from CSV: {e}")
            return []
    
    async def get_historical_data(self, entity_id: str, start_date: datetime, 
                                end_date: datetime) -> pd.DataFrame:
        """Get historical data for an entity from CSV"""
        try:
            # Read CSV file
            df = pd.read_csv(self.file_path, delimiter=self.delimiter, encoding=self.encoding)
            
            # Look for date column
            date_columns = [col for col in df.columns if 'date' in col.lower()]
            if not date_columns:
                logger.warning("No date column found in CSV")
                return pd.DataFrame()
            
            date_col = date_columns[0]
            df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
            
            # Filter by entity_id and date range
            entity_columns = [col for col in df.columns if 'id' in col.lower() or 'symbol' in col.lower()]
            if entity_columns:
                entity_col = entity_columns[0]
                filtered_df = df[
                    (df[entity_col] == entity_id) &
                    (df[date_col] >= start_date) &
                    (df[date_col] <= end_date)
                ]
            else:
                filtered_df = df[
                    (df[date_col] >= start_date) &
                    (df[date_col] <= end_date)
                ]
            
            logger.info(f"Retrieved {len(filtered_df)} historical records for {entity_id}")
            return filtered_df
            
        except Exception as e:
            logger.error(f"Error getting historical data for {entity_id}: {e}")
            return pd.DataFrame()
    
    async def _create_entity_from_row(self, row: pd.Series) -> Optional[FinancialEntity]:
        """Create entity from CSV row"""
        try:
            entity_id = str(row.get('id', str(uuid.uuid4())))
            
            if self.entity_type.lower() == 'company':
                return await self._create_company_entity(row, entity_id)
            elif self.entity_type.lower() == 'stock':
                return await self._create_stock_entity(row, entity_id)
            elif self.entity_type.lower() == 'person':
                return await self._create_person_entity(row, entity_id)
            elif self.entity_type.lower() == 'institution':
                return await self._create_institution_entity(row, entity_id)
            else:
                # Generic entity
                return await self._create_generic_entity(row, entity_id)
                
        except Exception as e:
            logger.error(f"Error creating entity from row: {e}")
            return None
    
    async def _create_company_entity(self, row: pd.Series, entity_id: str) -> FinancialEntity:
        """Create company entity from row"""
        company = Company(
            id=entity_id,
            name=row.get('name', row.get('company_name', 'Unknown Company')),
            ticker=row.get('ticker', row.get('symbol')),
            sector=row.get('sector'),
            industry=row.get('industry'),
            country=row.get('country'),
            market_cap=float(row.get('market_cap', 0)),
            employees=int(row.get('employees', 0)),
            website=row.get('website'),
            description=row.get('description')
        )
        
        return FinancialEntity(
            id=company.id,
            type=EntityType.COMPANY,
            name=company.name,
            symbol=company.ticker,
            properties=company.dict()
        )
    
    async def _create_stock_entity(self, row: pd.Series, entity_id: str) -> FinancialEntity:
        """Create stock entity from row"""
        stock = Stock(
            id=entity_id,
            symbol=row.get('symbol', row.get('ticker')),
            company_id=row.get('company_id'),
            exchange=row.get('exchange'),
            currency=row.get('currency'),
            shares_outstanding=int(row.get('shares_outstanding', 0)),
            beta=float(row.get('beta', 0)),
            pe_ratio=float(row.get('pe_ratio', 0)),
            pb_ratio=float(row.get('pb_ratio', 0)),
            dividend_yield=float(row.get('dividend_yield', 0))
        )
        
        return FinancialEntity(
            id=stock.id,
            type=EntityType.STOCK,
            name=f"{row.get('company_name', 'Unknown')} Stock",
            symbol=stock.symbol,
            properties=stock.dict()
        )
    
    async def _create_person_entity(self, row: pd.Series, entity_id: str) -> FinancialEntity:
        """Create person entity from row"""
        person = Person(
            id=entity_id,
            name=row.get('name', 'Unknown Person'),
            title=row.get('title', row.get('position')),
            company_id=row.get('company_id'),
            bio=row.get('bio', row.get('biography'))
        )
        
        return FinancialEntity(
            id=person.id,
            type=EntityType.PERSON,
            name=person.name,
            symbol=None,
            properties=person.dict()
        )
    
    async def _create_institution_entity(self, row: pd.Series, entity_id: str) -> FinancialEntity:
        """Create institution entity from row"""
        institution = Institution(
            id=entity_id,
            name=row.get('name', row.get('institution_name', 'Unknown Institution')),
            type=row.get('type', row.get('institution_type')),
            country=row.get('country'),
            assets=float(row.get('assets', 0))
        )
        
        return FinancialEntity(
            id=institution.id,
            type=EntityType.INSTITUTION,
            name=institution.name,
            symbol=None,
            properties=institution.dict()
        )
    
    async def _create_generic_entity(self, row: pd.Series, entity_id: str) -> FinancialEntity:
        """Create generic entity from row"""
        entity_type_str = row.get('type', self.entity_type)
        try:
            entity_type = EntityType(entity_type_str)
        except ValueError:
            entity_type = EntityType.COMPANY  # Default fallback
        
        return FinancialEntity(
            id=entity_id,
            type=entity_type,
            name=row.get('name', 'Unknown Entity'),
            symbol=row.get('symbol'),
            properties=row.to_dict()
        )
    
    async def _create_relationship_from_row(self, row: pd.Series, relationship_columns: List[str]) -> Optional[GenericRelationship]:
        """Create relationship from CSV row"""
        try:
            # Look for source and target columns
            source_col = None
            target_col = None
            
            for col in row.index:
                if 'source' in col.lower():
                    source_col = col
                elif 'target' in col.lower():
                    target_col = col
            
            if not source_col or not target_col:
                return None
            
            source_id = str(row[source_col])
            target_id = str(row[target_col])
            
            # Determine relationship type
            rel_type = RelationshipType.OWNS  # Default
            for col in relationship_columns:
                if col in row and row[col]:
                    try:
                        rel_type = RelationshipType(row[col])
                        break
                    except ValueError:
                        continue
            
            # Create relationship
            rel = GenericRelationship(
                id=f"{source_id}_{rel_type.value}_{target_id}",
                source_id=source_id,
                target_id=target_id,
                relationship_type=rel_type,
                properties=row.to_dict()
            )
            
            return rel
            
        except Exception as e:
            logger.error(f"Error creating relationship from row: {e}")
            return None
    
    def get_csv_schema(self) -> Dict[str, Any]:
        """Get CSV file schema"""
        try:
            df = pd.read_csv(self.file_path, delimiter=self.delimiter, encoding=self.encoding, nrows=1)
            
            schema = {
                "columns": list(df.columns),
                "data_types": df.dtypes.to_dict(),
                "sample_data": df.iloc[0].to_dict() if len(df) > 0 else {}
            }
            
            return schema
            
        except Exception as e:
            logger.error(f"Error getting CSV schema: {e}")
            return {}
    
    def validate_csv_format(self) -> Dict[str, Any]:
        """Validate CSV file format"""
        try:
            validation_result = {
                "is_valid": True,
                "errors": [],
                "warnings": []
            }
            
            # Check if file exists
            import os
            if not os.path.exists(self.file_path):
                validation_result["is_valid"] = False
                validation_result["errors"].append("File does not exist")
                return validation_result
            
            # Try to read CSV
            try:
                df = pd.read_csv(self.file_path, delimiter=self.delimiter, encoding=self.encoding)
            except Exception as e:
                validation_result["is_valid"] = False
                validation_result["errors"].append(f"Failed to read CSV: {str(e)}")
                return validation_result
            
            # Check required columns based on entity type
            required_columns = self._get_required_columns()
            missing_columns = [col for col in required_columns if col not in df.columns]
            
            if missing_columns:
                validation_result["warnings"].append(f"Missing recommended columns: {missing_columns}")
            
            # Check for empty rows
            empty_rows = df.isnull().all(axis=1).sum()
            if empty_rows > 0:
                validation_result["warnings"].append(f"Found {empty_rows} empty rows")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Error validating CSV format: {e}")
            return {"is_valid": False, "errors": [str(e)], "warnings": []}
    
    def _get_required_columns(self) -> List[str]:
        """Get required columns based on entity type"""
        if self.entity_type.lower() == 'company':
            return ['name', 'ticker']
        elif self.entity_type.lower() == 'stock':
            return ['symbol', 'company_id']
        elif self.entity_type.lower() == 'person':
            return ['name']
        elif self.entity_type.lower() == 'institution':
            return ['name']
        else:
            return ['name']
