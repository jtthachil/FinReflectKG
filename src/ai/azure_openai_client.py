"""
Azure OpenAI client integration for FinReflectKG
Provides LLM capabilities for financial knowledge graph analysis
"""

import asyncio
import json
import time
from typing import Dict, Any, List, Optional, Union, AsyncGenerator
from dataclasses import dataclass, field
from datetime import datetime
import logging
from loguru import logger

from openai import AsyncAzureOpenAI
from openai.types.chat import ChatCompletionChunk
import tiktoken

from ..core.metrics import record_counter, record_histogram, profile_async_function


@dataclass
class AzureOpenAIConfig:
    """Configuration for Azure OpenAI."""
    api_key: str
    endpoint: str
    api_version: str = "2024-02-15-preview"
    deployment_name: str = "gpt-4"
    max_tokens: int = 4000
    temperature: float = 0.1
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0


@dataclass
class LLMRequest:
    """LLM request structure."""
    prompt: str
    system_message: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    model: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LLMResponse:
    """LLM response structure."""
    content: str
    model: str
    usage: Dict[str, Any]
    finish_reason: str
    response_time: float
    cost_estimate: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FinancialAnalysisPrompt:
    """Predefined financial analysis prompts."""
    entity_analysis = """
    Analyze the following financial entity and provide insights:
    Entity: {entity_name}
    Type: {entity_type}
    Sector: {sector}
    Industry: {industry}
    Market Cap: {market_cap}
    
    Please provide:
    1. Key business insights
    2. Financial health assessment
    3. Risk factors
    4. Market position analysis
    5. Investment considerations
    """
    
    relationship_analysis = """
    Analyze the relationship between these financial entities:
    Source: {source_entity}
    Target: {target_entity}
    Relationship Type: {relationship_type}
    
    Please provide:
    1. Nature of the relationship
    2. Business implications
    3. Risk assessment
    4. Regulatory considerations
    5. Market impact analysis
    """
    
    graph_insights = """
    Analyze this financial knowledge graph:
    Total Nodes: {node_count}
    Total Edges: {edge_count}
    Node Types: {node_types}
    Edge Types: {edge_types}
    
    Please provide:
    1. Graph structure insights
    2. Key patterns identified
    3. Risk concentration analysis
    4. Market correlation insights
    5. Recommendations for further analysis
    """
    
    anomaly_detection = """
    Analyze these financial metrics for anomalies:
    Metrics: {metrics}
    Time Period: {time_period}
    Historical Data: {historical_data}
    
    Please provide:
    1. Anomaly identification
    2. Potential causes
    3. Risk assessment
    4. Recommended actions
    5. Monitoring suggestions
    """


class AzureOpenAIClient:
    """Azure OpenAI client for financial analysis."""
    
    def __init__(self, config: AzureOpenAIConfig):
        self.config = config
        self.client = AsyncAzureOpenAI(
            api_key=config.api_key,
            azure_endpoint=config.endpoint,
            api_version=config.api_version
        )
        self.tokenizer = tiktoken.encoding_for_model("gpt-4")
        self.request_count = 0
        self.total_tokens = 0
        self.total_cost = 0.0
        
        # Cost per 1K tokens (approximate)
        self.cost_per_1k_tokens = {
            "gpt-4": 0.03,  # Input
            "gpt-4-32k": 0.06,
            "gpt-3.5-turbo": 0.0015,
        }
    
    async def analyze_financial_entity(self, entity_data: Dict[str, Any]) -> LLMResponse:
        """Analyze a financial entity using LLM."""
        prompt = FinancialAnalysisPrompt.entity_analysis.format(
            entity_name=entity_data.get("name", "Unknown"),
            entity_type=entity_data.get("type", "Unknown"),
            sector=entity_data.get("sector", "Unknown"),
            industry=entity_data.get("industry", "Unknown"),
            market_cap=entity_data.get("market_cap", "Unknown")
        )
        
        system_message = """
        You are a financial analyst expert. Provide clear, actionable insights 
        based on the financial data provided. Focus on practical business implications 
        and risk assessment.
        """
        
        request = LLMRequest(
            prompt=prompt,
            system_message=system_message,
            metadata={"analysis_type": "entity_analysis", "entity_id": entity_data.get("id")}
        )
        
        return await self._make_request(request)
    
    async def analyze_relationship(self, source_entity: Dict[str, Any], 
                                 target_entity: Dict[str, Any], 
                                 relationship_type: str) -> LLMResponse:
        """Analyze a relationship between financial entities."""
        prompt = FinancialAnalysisPrompt.relationship_analysis.format(
            source_entity=source_entity.get("name", "Unknown"),
            target_entity=target_entity.get("name", "Unknown"),
            relationship_type=relationship_type
        )
        
        system_message = """
        You are a financial relationship analyst. Analyze the business implications 
        of financial relationships, focusing on risk, compliance, and market impact.
        """
        
        request = LLMRequest(
            prompt=prompt,
            system_message=system_message,
            metadata={
                "analysis_type": "relationship_analysis",
                "source_id": source_entity.get("id"),
                "target_id": target_entity.get("id")
            }
        )
        
        return await self._make_request(request)
    
    async def analyze_graph_structure(self, graph_stats: Dict[str, Any]) -> LLMResponse:
        """Analyze the overall graph structure."""
        prompt = FinancialAnalysisPrompt.graph_insights.format(
            node_count=graph_stats.get("total_nodes", 0),
            edge_count=graph_stats.get("total_edges", 0),
            node_types=json.dumps(graph_stats.get("node_types", {})),
            edge_types=json.dumps(graph_stats.get("edge_types", {}))
        )
        
        system_message = """
        You are a financial knowledge graph analyst. Analyze the structure and 
        patterns in financial networks to identify insights, risks, and opportunities.
        """
        
        request = LLMRequest(
            prompt=prompt,
            system_message=system_message,
            metadata={"analysis_type": "graph_analysis"}
        )
        
        return await self._make_request(request)
    
    async def detect_anomalies(self, metrics_data: Dict[str, Any]) -> LLMResponse:
        """Detect anomalies in financial metrics."""
        prompt = FinancialAnalysisPrompt.anomaly_detection.format(
            metrics=json.dumps(metrics_data.get("metrics", {})),
            time_period=metrics_data.get("time_period", "Unknown"),
            historical_data=json.dumps(metrics_data.get("historical_data", {}))
        )
        
        system_message = """
        You are a financial risk analyst specializing in anomaly detection. 
        Identify unusual patterns, assess risks, and provide actionable recommendations.
        """
        
        request = LLMRequest(
            prompt=prompt,
            system_message=system_message,
            metadata={"analysis_type": "anomaly_detection"}
        )
        
        return await self._make_request(request)
    
    @profile_async_function("azure_openai_request")
    async def _make_request(self, request: LLMRequest) -> LLMResponse:
        """Make a request to Azure OpenAI."""
        start_time = time.time()
        
        try:
            # Prepare messages
            messages = []
            if request.system_message:
                messages.append({"role": "system", "content": request.system_message})
            messages.append({"role": "user", "content": request.prompt})
            
            # Get token count for cost estimation
            token_count = self._count_tokens(request.prompt)
            
            # Make the request
            response = await self.client.chat.completions.create(
                model=request.model or self.config.deployment_name,
                messages=messages,
                max_tokens=request.max_tokens or self.config.max_tokens,
                temperature=request.temperature or self.config.temperature,
                timeout=request.timeout
            )
            
            # Calculate response time and cost
            response_time = time.time() - start_time
            cost_estimate = self._estimate_cost(token_count, response.usage.total_tokens)
            
            # Update metrics
            self._update_metrics(response.usage, cost_estimate, response_time)
            
            return LLMResponse(
                content=response.choices[0].message.content,
                model=response.model,
                usage=response.usage.model_dump(),
                finish_reason=response.choices[0].finish_reason,
                response_time=response_time,
                cost_estimate=cost_estimate,
                metadata=request.metadata
            )
            
        except Exception as e:
            logger.error(f"Azure OpenAI request failed: {e}")
            record_counter("azure_openai_errors", 1, {"error_type": type(e).__name__})
            raise
    
    async def stream_analysis(self, request: LLMRequest) -> AsyncGenerator[str, None]:
        """Stream analysis results."""
        start_time = time.time()
        
        try:
            messages = []
            if request.system_message:
                messages.append({"role": "system", "content": request.system_message})
            messages.append({"role": "user", "content": request.prompt})
            
            stream = await self.client.chat.completions.create(
                model=request.model or self.config.deployment_name,
                messages=messages,
                max_tokens=request.max_tokens or self.config.max_tokens,
                temperature=request.temperature or self.config.temperature,
                stream=True,
                timeout=request.timeout
            )
            
            full_content = ""
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_content += content
                    yield content
            
            # Record metrics after completion
            response_time = time.time() - start_time
            token_count = self._count_tokens(full_content)
            cost_estimate = self._estimate_cost(token_count, token_count)
            self._update_metrics({"total_tokens": token_count}, cost_estimate, response_time)
            
        except Exception as e:
            logger.error(f"Azure OpenAI streaming failed: {e}")
            record_counter("azure_openai_streaming_errors", 1, {"error_type": type(e).__name__})
            raise
    
    def _count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        return len(self.tokenizer.encode(text))
    
    def _estimate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Estimate cost based on token usage."""
        model = self.config.deployment_name
        if "gpt-4" in model:
            cost_per_1k_input = 0.03
            cost_per_1k_output = 0.06
        elif "gpt-3.5" in model:
            cost_per_1k_input = 0.0015
            cost_per_1k_output = 0.002
        else:
            cost_per_1k_input = 0.03
            cost_per_1k_output = 0.06
        
        input_cost = (input_tokens / 1000) * cost_per_1k_input
        output_cost = (output_tokens / 1000) * cost_per_1k_output
        
        return input_cost + output_cost
    
    def _update_metrics(self, usage: Dict[str, Any], cost: float, response_time: float):
        """Update metrics and counters."""
        self.request_count += 1
        self.total_tokens += usage.get("total_tokens", 0)
        self.total_cost += cost
        
        # Record metrics
        record_counter("azure_openai_requests", 1)
        record_counter("azure_openai_tokens", usage.get("total_tokens", 0))
        record_histogram("azure_openai_response_time", response_time)
        record_gauge("azure_openai_total_cost", self.total_cost)
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get usage statistics."""
        return {
            "request_count": self.request_count,
            "total_tokens": self.total_tokens,
            "total_cost": self.total_cost,
            "average_cost_per_request": self.total_cost / self.request_count if self.request_count > 0 else 0,
            "average_tokens_per_request": self.total_tokens / self.request_count if self.request_count > 0 else 0
        }
    
    async def batch_analyze(self, requests: List[LLMRequest], 
                           max_concurrent: int = 5) -> List[LLMResponse]:
        """Analyze multiple requests concurrently."""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def process_request(req: LLMRequest) -> LLMResponse:
            async with semaphore:
                return await self._make_request(req)
        
        tasks = [process_request(req) for req in requests]
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check Azure OpenAI service health."""
        try:
            start_time = time.time()
            
            # Simple health check request
            response = await self.client.chat.completions.create(
                model=self.config.deployment_name,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10,
                timeout=10
            )
            
            response_time = time.time() - start_time
            
            return {
                "status": "healthy",
                "response_time": response_time,
                "model": response.model,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }


class FinancialLLMAnalyzer:
    """High-level financial analysis using LLM."""
    
    def __init__(self, azure_client: AzureOpenAIClient):
        self.client = azure_client
    
    async def analyze_portfolio_risk(self, portfolio_data: Dict[str, Any]) -> LLMResponse:
        """Analyze portfolio risk using LLM."""
        prompt = f"""
        Analyze the risk profile of this investment portfolio:
        
        Portfolio Composition:
        {json.dumps(portfolio_data.get('holdings', {}), indent=2)}
        
        Market Conditions:
        {portfolio_data.get('market_conditions', 'Unknown')}
        
        Risk Tolerance: {portfolio_data.get('risk_tolerance', 'Unknown')}
        Investment Horizon: {portfolio_data.get('investment_horizon', 'Unknown')}
        
        Please provide:
        1. Risk assessment (low/medium/high)
        2. Key risk factors
        3. Diversification analysis
        4. Risk mitigation strategies
        5. Monitoring recommendations
        """
        
        request = LLMRequest(
            prompt=prompt,
            system_message="You are a portfolio risk analyst. Provide comprehensive risk assessment and recommendations.",
            metadata={"analysis_type": "portfolio_risk_analysis"}
        )
        
        return await self.client._make_request(request)
    
    async def generate_investment_report(self, company_data: Dict[str, Any]) -> LLMResponse:
        """Generate comprehensive investment report."""
        prompt = f"""
        Generate a comprehensive investment report for:
        
        Company: {company_data.get('name', 'Unknown')}
        Ticker: {company_data.get('ticker', 'Unknown')}
        Sector: {company_data.get('sector', 'Unknown')}
        Industry: {company_data.get('industry', 'Unknown')}
        Market Cap: {company_data.get('market_cap', 'Unknown')}
        Financial Metrics: {json.dumps(company_data.get('financial_metrics', {}), indent=2)}
        
        Please provide:
        1. Executive Summary
        2. Business Overview
        3. Financial Analysis
        4. Risk Assessment
        5. Investment Thesis
        6. Valuation Analysis
        7. Investment Recommendation
        8. Key Risks and Considerations
        """
        
        request = LLMRequest(
            prompt=prompt,
            system_message="You are a senior investment analyst. Generate professional investment reports.",
            metadata={"analysis_type": "investment_report"}
        )
        
        return await self.client._make_request(request)
    
    async def analyze_market_sentiment(self, market_data: Dict[str, Any]) -> LLMResponse:
        """Analyze market sentiment and trends."""
        prompt = f"""
        Analyze the current market sentiment and trends:
        
        Market Data:
        {json.dumps(market_data.get('indicators', {}), indent=2)}
        
        Recent Events:
        {market_data.get('recent_events', 'None specified')}
        
        Economic Indicators:
        {json.dumps(market_data.get('economic_indicators', {}), indent=2)}
        
        Please provide:
        1. Overall market sentiment
        2. Key trends identified
        3. Risk factors
        4. Opportunities
        5. Market outlook
        6. Investment implications
        """
        
        request = LLMRequest(
            prompt=prompt,
            system_message="You are a market analyst. Provide market sentiment analysis and trend identification.",
            metadata={"analysis_type": "market_sentiment"}
        )
        
        return await self.client._make_request(request)


# Factory function for creating Azure OpenAI client
def create_azure_openai_client(
    api_key: str,
    endpoint: str,
    deployment_name: str = "gpt-4",
    **kwargs
) -> AzureOpenAIClient:
    """Create Azure OpenAI client with configuration."""
    config = AzureOpenAIConfig(
        api_key=api_key,
        endpoint=endpoint,
        deployment_name=deployment_name,
        **kwargs
    )
    return AzureOpenAIClient(config)


def create_financial_analyzer(azure_client: AzureOpenAIClient) -> FinancialLLMAnalyzer:
    """Create financial LLM analyzer."""
    return FinancialLLMAnalyzer(azure_client)
