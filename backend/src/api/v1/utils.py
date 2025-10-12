from fastapi import APIRouter, Query, HTTPException, status
from fastapi.responses import RedirectResponse
import httpx
from typing import Optional
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from loguru import logger

from src.core.settings import get_settings
from src.services.search import find_official_website
from fastapi_simple_rate_limiter import rate_limiter

router = APIRouter()
settings = get_settings()

async def fetch_with_scraper(client: httpx.AsyncClient, url: str) -> httpx.Response:
    """Fetch URL with ScraperAPI if available, otherwise direct request (silent fallback)."""
    if not settings.SCRAPER_API_KEY or settings.SCRAPER_API_KEY == "":
        # Silent fallback - no warning needed, this is expected behavior
        return await client.get(url, timeout=10)
    logger.info(f"Using ScraperAPI for URL: {url}")
    scraper_url = "http://api.scraperapi.com"
    params = {'api_key': settings.SCRAPER_API_KEY, 'url': url}
    return await client.get(scraper_url, params=params, timeout=30)

async def find_favicon_url(url: str, client: httpx.AsyncClient) -> Optional[str]:
    base_url = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
    ico_url = urljoin(base_url, "/favicon.ico")
    try:
        ico_check = await client.head(ico_url, timeout=5)
        if ico_check.status_code == 200 and 'image' in ico_check.headers.get('content-type', ''):
            logger.info(f"Found favicon for {url} at default /favicon.ico")
            return ico_url
    except httpx.RequestError:
        pass
    logger.info(f"Checking HTML for favicon link in {url}")
    try:
        response = await client.get(url, timeout=10)
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        if e.response.status_code in [401, 403]:
            logger.warning(f"Direct access to {url} failed ({e.response.status_code}). Retrying with scraper.")
            response = await fetch_with_scraper(client, url)
            response.raise_for_status()
        else:
            raise
    soup = BeautifulSoup(response.text, "html.parser")
    icon_rels = ["icon", "shortcut icon", "apple-touch-icon"]
    icon_link = soup.find("link", rel=lambda r: r and r.lower() in icon_rels)
    if icon_link and icon_link.has_attr("href"):
        favicon_href = icon_link["href"]
        favicon_url = urljoin(str(response.url), favicon_href)

        # --- FIX: Add a check to ignore generic scraper favicons ---
        if "scraperapi.com" in favicon_url:
            logger.warning(f"Ignoring generic scraper favicon for {url}")
            return None # Explicitly return None to continue searching

        logger.success(f"Successfully found favicon for {url} at {favicon_url}")
        return favicon_url
    return None

async def fetch_favicon_bytes(brand_name: str) -> Optional[bytes]:
    """Finds a brand's favicon and returns its raw bytes."""
    logger.info(f"Fetching favicon bytes for PDF: '{brand_name}'")
    try:
        website_url = await find_official_website(brand_name)
        if not website_url:
            return None
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        async with httpx.AsyncClient(follow_redirects=True, headers=headers) as client:
            favicon_url = await find_favicon_url(website_url, client)
            if not favicon_url:
                return None
            
            response = await client.get(favicon_url, timeout=10)
            response.raise_for_status()
            return response.content
    except Exception as e:
        logger.warning(f"Could not fetch favicon bytes for '{brand_name}': {e}")
        return None

@router.get("/favicon", response_class=RedirectResponse, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
@rate_limiter(limit=200, seconds=60)
async def get_favicon(
    url: Optional[str] = Query(None),
    brandName: Optional[str] = Query(None)
) -> RedirectResponse:
    """
    Finds and redirects to the favicon for a given URL or brand name.
    Prioritizes brandName if both are provided.
    Returns a fallback favicon if the real one cannot be fetched (graceful degradation).
    """
    # Fallback favicon URL (generic icon)
    FALLBACK_FAVICON = "https://www.google.com/s2/favicons?domain=example.com&sz=32"
    
    if not brandName and not url:
        raise HTTPException(status_code=400, detail="Either 'url' or 'brandName' query parameter is required.")

    # Validate inputs - reject invalid/undefined values
    if brandName and (not brandName.strip() or brandName.lower() in ['undefined', 'null', 'none']):
        logger.warning(f"Invalid brandName provided: '{brandName}', using fallback")
        return RedirectResponse(url=FALLBACK_FAVICON)
    
    if url and (not url.strip() or url.lower() in ['undefined', 'null', 'none']):
        logger.warning(f"Invalid URL provided: '{url}', using fallback")
        return RedirectResponse(url=FALLBACK_FAVICON)

    final_url = url
    if brandName:
        logger.info(f"Initiating favicon search for brand: '{brandName}'")
        final_url = await find_official_website(brandName)
        if not final_url:
            logger.warning(f"Could not find website for '{brandName}', using fallback")
            return RedirectResponse(url=FALLBACK_FAVICON)
    
    if not final_url:
        return RedirectResponse(url=FALLBACK_FAVICON)

    if not final_url.startswith('http'):
        final_url = 'https://' + final_url

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    async with httpx.AsyncClient(follow_redirects=True, headers=headers) as client:
        try:
            favicon_url = await find_favicon_url(final_url, client)
            if favicon_url:
                return RedirectResponse(url=favicon_url)
            # No favicon found - use fallback instead of error
            logger.info(f"No favicon found for {final_url}, using fallback")
            return RedirectResponse(url=FALLBACK_FAVICON)
        except httpx.HTTPStatusError as e:
            # 403, 404, etc - use fallback instead of crashing
            logger.info(f"HTTP error {e.response.status_code} for {final_url}, using fallback")
            return RedirectResponse(url=FALLBACK_FAVICON)
        except httpx.RequestError as e:
            # Network errors - use fallback
            logger.info(f"Network error for {final_url}: {e}, using fallback")
            return RedirectResponse(url=FALLBACK_FAVICON)
        except Exception as e:
            # Any other error - use fallback instead of 500
            logger.warning(f"Unexpected error fetching favicon for {final_url}: {e}, using fallback")
            return RedirectResponse(url=FALLBACK_FAVICON)