import requests
import logging
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WebScrapingEngine:
    """
    Unified engine for web scraping and SEO analysis.
    Refactored from pythonDataScraping and web-scraping into a single cohesive module.
    """
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }

    def analyze_url(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Scrapes a given URL to extract on-page SEO metrics and structural data.
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as e:
            logger.error(f"Error fetching the URL {url}: {str(e)}")
            return None

        soup = BeautifulSoup(response.text, 'html.parser')
        
        # --- Extract Structural and SEO Data ---
        
        # 1. Title Tag
        title = soup.find('title').get_text(strip=True) if soup.find('title') else 'No title found'

        # 2. Meta Description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        meta_description = meta_desc['content'] if meta_desc else 'No meta description found'

        # 3. Headers (H1, H2)
        h1 = soup.find('h1').get_text(strip=True) if soup.find('h1') else 'No H1 header found'
        h2_tags = [h2.get_text(strip=True) for h2 in soup.find_all('h2')]

        # 4. Word Count
        body_text = soup.find('body').get_text(strip=True) if soup.find('body') else ''
        word_count = len(body_text.split())

        # 5. Structural Elements (Scripts and Styles)
        scripts_count = len(soup.find_all('script'))
        styles_count = len(soup.find_all('style'))

        seo_data = {
            "url": url,
            "title": title,
            "meta_description": meta_description,
            "h1_header": h1,
            "h2_headers": h2_tags,
            "word_count": word_count,
            "structural_metrics": {
                "scripts_count": scripts_count,
                "styles_count": styles_count
            }
        }

        logger.info(f"Successfully analyzed URL: {url}")
        return seo_data
