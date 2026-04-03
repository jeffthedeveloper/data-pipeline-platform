from fastapi import FastAPI, HTTPException
from typing import List, Dict, Any
import logging
from .scrapers.transport_cost_scraper import TransportCostScraper
from .scrapers.web_engine import WebScrapingEngine

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Data Pipeline & Scraping Platform",
    description="Enterprise-grade ETL and data harvesting engine for business intelligence.",
    version="1.0.0"
)

@app.get("/")
async def root():
    return {"status": "online", "message": "Data Pipeline Platform API is running."}

@app.post("/ingest/transport-costs", response_model=Dict[str, Any])
async def ingest_transport_costs():
    """
    Triggers the ingestion of transport cost data from configured email sources.
    """
    try:
        scraper = TransportCostScraper()
        data = scraper.fetch_receipts()
        # In a real scenario, this would be saved to a database
        return {
            "status": "success",
            "records_processed": len(data),
            "total_value": sum(item['fare'] for item in data)
        }
    except Exception as e:
        logger.error(f"Failed to ingest transport costs: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during ingestion.")

@app.get("/scrape/seo-metrics", response_model=Dict[str, Any])
async def scrape_seo(url: str):
    """
    Extracts SEO metrics and structural data from a target URL.
    """
    engine = WebScrapingEngine()
    result = engine.analyze_url(url)
    if not result:
        raise HTTPException(status_code=404, detail="Could not analyze the provided URL.")
    return result
