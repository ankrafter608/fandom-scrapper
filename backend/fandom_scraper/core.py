import asyncio
import httpx
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional
from loguru import logger
from .models import WikiPage, WikiFile
import re

from markdownify import markdownify as md
import os

class FandomScraper:
    def __init__(self, wiki_name: str, user_agent: str = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"):
        self.wiki_name = wiki_name
        self.api_url = f"https://{wiki_name}.fandom.com/api.php"
        self.headers = {
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
        }
        self.client = httpx.AsyncClient(headers=self.headers, timeout=30.0, follow_redirects=True)

    async def close(self):
        await self.client.aclose()

    async def _get(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Make a GET request to the MediaWiki API."""
        params["format"] = "json"
        response = await self.client.get(self.api_url, params=params)
        response.raise_for_status()
        return response.json()

    async def get_page_info(self, title: str) -> Optional[WikiPage]:
        """Fetch full info for a single page."""
        logger.info(f"Fetching page: {title}")
        
        # 1. Get raw text and basic info
        params = {
            "action": "parse",
            "page": title,
            "prop": "text|categories|images|revid|displaytitle|links",
            "disableeditsection": 1,
        }
        
        try:
            data = await self._get(params)
            if "error" in data:
                logger.error(f"Error fetching {title}: {data['error'].get('info')}")
                return None
            
            parse_data = data["parse"]
            html_content = parse_data["text"]["*"]
            soup = BeautifulSoup(html_content, "html.parser")
            
            # Clean up HTML for text content
            for tag in soup(["script", "style", "nav", "footer", "button"]):
                tag.decompose()
            
            # Extract Infobox
            infobox_data = self._parse_infobox(soup)
            
            # Extract Categories
            categories = [c["*"] for c in parse_data.get("categories", []) if "missing" not in c]
            
            # Extract Images (full URLs)
            # Fandom API images list usually contains just filenames. 
            # We can get full URLs via query+imageinfo if needed, 
            # but for now let's just grab what's in the soup or the images list.
            image_filenames = [img for img in parse_data.get("images", [])]
            
            # Markdown conversion
            content_markdown = md(html_content, heading_style="ATX")
            content_text = soup.get_text(separator="\n", strip=True)
            
            return WikiPage(
                title=parse_data["title"],
                url=f"https://{self.wiki_name}.fandom.com/wiki/{parse_data['title'].replace(' ', '_')}",
                pageid=parse_data["pageid"],
                content_text=content_text,
                content_markdown=content_markdown,
                infobox=infobox_data,
                categories=categories,
                images=image_filenames
            )
        except Exception as e:
            logger.exception(f"Failed to scrape page {title}: {e}")
            return None

    async def download_image(self, filename: str, output_dir: str):
        """Download an image by filename."""
        params = {
            "action": "query",
            "titles": f"File:{filename}",
            "prop": "imageinfo",
            "iiprop": "url",
        }
        try:
            data = await self._get(params)
            pages = data.get("query", {}).get("pages", {})
            for pid, pdata in pages.items():
                if "imageinfo" in pdata:
                    url = pdata["imageinfo"][0]["url"]
                    resp = await self.client.get(url)
                    resp.raise_for_status()
                    
                    ext = filename.split(".")[-1] if "." in filename else "png"
                    safe_name = "".join(x for x in filename if x.isalnum() or x in ".-_").strip()
                    path = os.path.join(output_dir, safe_name)
                    
                    os.makedirs(output_dir, exist_ok=True)
                    with open(path, "wb") as f:
                        f.write(resp.content)
                    return path
        except Exception as e:
            logger.error(f"Failed to download image {filename}: {e}")
        return None

    def _parse_infobox(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract structured data from Fandom infoboxes."""
        infobox = {}
        # Fandom uses 'portable-infobox' or 'infobox' classes
        box = soup.find("aside", class_="portable-infobox") or soup.find("table", class_="infobox")
        
        if not box:
            return infobox
        
        # For portable-infobox
        for data_item in box.find_all("div", class_="pi-item"):
            label_tag = data_item.find("h3", class_="pi-data-label")
            value_tag = data_item.find("div", class_="pi-data-value")
            
            if label_tag and value_tag:
                key = label_tag.get_text(strip=True)
                val = value_tag.get_text(strip=True)
                infobox[key] = val
        
        # Fallback for table-based infoboxes
        if not infobox and isinstance(box, BeautifulSoup) or box.name == 'table':
            for tr in box.find_all("tr"):
                th = tr.find("th")
                td = tr.find("td")
                if th and td:
                    key = th.get_text(strip=True)
                    val = td.get_text(strip=True)
                    if key:
                        infobox[key] = val
                        
        return infobox

    async def get_category_pages(self, category_name: str) -> List[str]:
        """Get all page titles in a category."""
        if not category_name.startswith("Category:"):
            category_name = f"Category:{category_name}"
            
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": category_name,
            "cmlimit": "max",
        }
        
        titles = []
        while True:
            data = await self._get(params)
            members = data.get("query", {}).get("categorymembers", [])
            titles.extend([m["title"] for m in members if m["ns"] == 0]) # NS 0 is Main/Article
            
            if "continue" in data:
                params.update(data["continue"])
            else:
                break
                
        return titles

    async def search_pages(self, query: str, limit: int = 10) -> List[str]:
        """Search for pages matching a query."""
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "srlimit": limit,
        }
        data = await self._get(params)
        return [res["title"] for res in data.get("query", {}).get("search", [])]

    async def get_all_page_titles(self) -> List[str]:
        """Fetch ALL article titles from the wiki using allpages."""
        params = {
            "action": "query",
            "list": "allpages",
            "apnamespace": 0,
            "aplimit": "max",
        }
        
        titles = []
        while True:
            data = await self._get(params)
            pages = data.get("query", {}).get("allpages", [])
            titles.extend([p["title"] for p in pages])
            
            if "continue" in data:
                params.update(data["continue"])
            else:
                break
        
        logger.info(f"Found {len(titles)} total pages in {self.wiki_name}")
        return titles
