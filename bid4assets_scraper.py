import requests
import time
import json
import re
import smtplib
import logging
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin, urlparse
import random
import threading
from collections import defaultdict

# Enhanced logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bid4assets_scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class Bid4AssetsScraper:
    def __init__(self, use_proxy=False, proxy_list=None):
        self.base_url = "https://www.bid4assets.com"
        self.session = requests.Session()
        self.use_proxy = use_proxy
        self.proxy_list = proxy_list or []
        self.current_proxy = None
        self.driver = None
        self.auctions_cache = {}
        
        # Enhanced headers
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        }
        
        self.session.headers.update(self.headers)
        
    def setup_driver(self):
        """Setup Chrome driver with enhanced anti-detection"""
        try:
            options = Options()
            
            # Enhanced anti-detection
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            options.add_argument('--disable-extensions')
            options.add_argument('--disable-plugins')
            options.add_argument('--disable-images')
            options.add_argument('--disable-javascript')
            options.add_argument('--disable-web-security')
            options.add_argument('--allow-running-insecure-content')
            options.add_argument('--disable-features=VizDisplayCompositor')
            options.add_argument('--disable-ipc-flooding-protection')
            
            # Random window size
            width = random.randint(1200, 1920)
            height = random.randint(800, 1080)
            options.add_argument(f'--window-size={width},{height}')
            
            # Proxy if available
            if self.use_proxy and self.current_proxy:
                options.add_argument(f'--proxy-server={self.current_proxy}')
            
            # Set user agent
            user_agents = [
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            ]
            options.add_argument(f'--user-agent={random.choice(user_agents)}')
            
            self.driver = webdriver.Chrome(options=options)
            
            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            logger.info("Chrome driver setup completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup Chrome driver: {e}")
            return False
    
    def rotate_proxy(self):
        """Rotate to next available proxy"""
        if not self.proxy_list:
            return False
            
        if self.current_proxy in self.proxy_list:
            current_index = self.proxy_list.index(self.current_proxy)
            next_index = (current_index + 1) % len(self.proxy_list)
        else:
            next_index = 0
            
        self.current_proxy = self.proxy_list[next_index]
        logger.info(f"Rotated to proxy: {self.current_proxy}")
        return True
    
    def get_with_retry(self, url, max_retries=3):
        """Make HTTP request with retry logic"""
        for attempt in range(max_retries):
            try:
                if self.use_proxy and self.current_proxy:
                    proxies = {
                        'http': self.current_proxy,
                        'https': self.current_proxy
                    }
                    response = self.session.get(url, proxies=proxies, timeout=30)
                else:
                    response = self.session.get(url, timeout=30)
                
                if response.status_code == 200:
                    return response
                elif response.status_code == 403:
                    logger.warning(f"Access forbidden (403) on attempt {attempt + 1}")
                    if self.use_proxy:
                        self.rotate_proxy()
                else:
                    logger.warning(f"HTTP {response.status_code} on attempt {attempt + 1}")
                    
            except Exception as e:
                logger.error(f"Request failed on attempt {attempt + 1}: {e}")
                if self.use_proxy:
                    self.rotate_proxy()
                    
            time.sleep(random.uniform(2, 5))
            
        return None
    
    def handle_cookie_consent(self):
        """Handle cookie consent popup"""
        try:
            # Wait for cookie consent to appear
            wait = WebDriverWait(self.driver, 10)
            
            # Try multiple possible selectors for cookie consent
            cookie_selectors = [
                "button[data-testid='cookie-accept']",
                "button[class*='cookie']",
                "button[class*='accept']",
                "button[class*='consent']",
                "#cookie-accept",
                ".cookie-accept",
                "button:contains('Accept')",
                "button:contains('Agree')",
                "button:contains('OK')"
            ]
            
            for selector in cookie_selectors:
                try:
                    if selector.startswith("button:contains"):
                        # Handle text-based selection
                        text = selector.split("'")[1]
                        elements = self.driver.find_elements(By.XPATH, f"//button[contains(text(), '{text}')]")
                        if elements:
                            elements[0].click()
                            logger.info(f"Clicked cookie consent button with text: {text}")
                            time.sleep(2)
                            return True
                    else:
                        element = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))
                        element.click()
                        logger.info(f"Clicked cookie consent button: {selector}")
                        time.sleep(2)
                        return True
                except:
                    continue
            
            logger.info("No cookie consent found or already handled")
            return True
            
        except Exception as e:
            logger.warning(f"Cookie consent handling failed: {e}")
            return False
    
    def find_auctions_api(self):
        """Try to find auctions using API endpoints"""
        logger.info("Attempting to find auctions via API...")
        
        api_endpoints = [
            "/api/auctions",
            "/api/search",
            "/api/properties",
            "/api/tax-sales",
            "/api/county-auctions",
            "/api/current-auctions"
        ]
        
        for endpoint in api_endpoints:
            try:
                url = f"{self.base_url}{endpoint}"
                response = self.get_with_retry(url)
                
                if response and response.status_code == 200:
                    try:
                        data = response.json()
                        logger.info(f"Found API endpoint: {endpoint}")
                        return self.parse_api_response(data, endpoint)
                    except json.JSONDecodeError:
                        logger.info(f"API endpoint {endpoint} returned non-JSON response")
                        
            except Exception as e:
                logger.debug(f"API endpoint {endpoint} failed: {e}")
                
        return []
    
    def parse_api_response(self, data, endpoint):
        """Parse API response to extract auction information"""
        auctions = []
        
        try:
            # Handle different API response structures
            if isinstance(data, dict):
                # Look for common keys that might contain auction data
                possible_keys = ['auctions', 'properties', 'items', 'results', 'data', 'listings']
                
                for key in possible_keys:
                    if key in data and isinstance(data[key], list):
                        items = data[key]
                        break
                else:
                    # If no list found, try to extract from the root level
                    items = [data] if data else []
            elif isinstance(data, list):
                items = data
            else:
                items = []
            
            for item in items:
                if isinstance(item, dict):
                    auction = self.extract_auction_info(item)
                    if auction:
                        auctions.append(auction)
                        
        except Exception as e:
            logger.error(f"Error parsing API response: {e}")
            
        return auctions
    
    def extract_auction_info(self, item):
        """Extract auction information from data item"""
        try:
            auction = {}
            
            # Common field mappings
            field_mappings = {
                'title': ['title', 'name', 'property_name', 'description'],
                'location': ['location', 'address', 'county', 'state', 'city'],
                'price': ['price', 'starting_bid', 'minimum_bid', 'current_bid'],
                'end_date': ['end_date', 'end_time', 'closing_date', 'auction_end'],
                'auction_id': ['id', 'auction_id', 'property_id', 'listing_id'],
                'status': ['status', 'auction_status', 'state']
            }
            
            for field, possible_keys in field_mappings.items():
                for key in possible_keys:
                    if key in item and item[key]:
                        auction[field] = item[key]
                        break
            
            # Additional processing
            if 'location' in auction:
                # Clean up location data
                location = auction['location']
                if isinstance(location, dict):
                    parts = []
                    for loc_key in ['city', 'state', 'county']:
                        if loc_key in location and location[loc_key]:
                            parts.append(str(location[loc_key]))
                    auction['location'] = ', '.join(parts)
            
            # Validate that we have at least some basic info
            if auction.get('title') or auction.get('location') or auction.get('auction_id'):
                return auction
                
        except Exception as e:
            logger.debug(f"Error extracting auction info: {e}")
            
        return None
    
    def find_auctions_browser(self):
        """Find auctions using browser automation"""
        logger.info("Attempting to find auctions via browser...")
        
        try:
            if not self.setup_driver():
                return []
            
            # Navigate to main page
            self.driver.get(self.base_url)
            time.sleep(3)
            
            # Handle cookie consent
            self.handle_cookie_consent()
            
            # Try multiple navigation strategies
            navigation_strategies = [
                self.navigate_to_auctions_page,
                self.navigate_to_search_page,
                self.navigate_to_properties_page,
                self.navigate_to_tax_sales_page
            ]
            
            for strategy in navigation_strategies:
                try:
                    logger.info(f"Trying navigation strategy: {strategy.__name__}")
                    if strategy():
                        auctions = self.extract_auctions_from_page()
                        if auctions:
                            logger.info(f"Found {len(auctions)} auctions using {strategy.__name__}")
                            return auctions
                except Exception as e:
                    logger.warning(f"Navigation strategy {strategy.__name__} failed: {e}")
                    continue
            
            logger.warning("All navigation strategies failed")
            return []
            
        except Exception as e:
            logger.error(f"Browser-based auction search failed: {e}")
            return []
        finally:
            if self.driver:
                self.driver.quit()
    
    def navigate_to_auctions_page(self):
        """Navigate to auctions page"""
        try:
            # Look for auction-related links
            auction_links = [
                "//a[contains(text(), 'Auctions')]",
                "//a[contains(text(), 'Current Auctions')]",
                "//a[contains(text(), 'Tax Sales')]",
                "//a[contains(text(), 'Properties')]",
                "//a[contains(@href, 'auction')]",
                "//a[contains(@href, 'property')]",
                "//a[contains(@href, 'tax')]"
            ]
            
            for xpath in auction_links:
                try:
                    elements = self.driver.find_elements(By.XPATH, xpath)
                    if elements:
                        elements[0].click()
                        logger.info(f"Clicked auction link: {xpath}")
                        time.sleep(5)
                        return True
                except:
                    continue
            
            # Try direct navigation
            auction_urls = [
                f"{self.base_url}/auctions",
                f"{self.base_url}/current-auctions",
                f"{self.base_url}/tax-sales",
                f"{self.base_url}/properties"
            ]
            
            for url in auction_urls:
                try:
                    self.driver.get(url)
                    time.sleep(3)
                    if "auction" in self.driver.title.lower() or "property" in self.driver.title.lower():
                        logger.info(f"Successfully navigated to: {url}")
                        return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Navigation to auctions page failed: {e}")
            return False
    
    def navigate_to_search_page(self):
        """Navigate to search page"""
        try:
            # Look for search functionality
            search_selectors = [
                "input[type='search']",
                "input[name='search']",
                "input[placeholder*='search']",
                "input[placeholder*='Search']",
                ".search-input",
                "#search"
            ]
            
            for selector in search_selectors:
                try:
                    element = self.driver.find_element(By.CSS_SELECTOR, selector)
                    element.click()
                    element.send_keys("tax auction")
                    time.sleep(2)
                    
                    # Look for search button
                    search_buttons = [
                        "button[type='submit']",
                        "input[type='submit']",
                        ".search-button",
                        "button:contains('Search')"
                    ]
                    
                    for btn_selector in search_buttons:
                        try:
                            if btn_selector.startswith("button:contains"):
                                text = btn_selector.split("'")[1]
                                btn = self.driver.find_element(By.XPATH, f"//button[contains(text(), '{text}')]")
                            else:
                                btn = self.driver.find_element(By.CSS_SELECTOR, btn_selector)
                            btn.click()
                            time.sleep(5)
                            return True
                        except:
                            continue
                            
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Navigation to search page failed: {e}")
            return False
    
    def navigate_to_properties_page(self):
        """Navigate to properties page"""
        try:
            # Try direct navigation to properties
            property_urls = [
                f"{self.base_url}/properties",
                f"{self.base_url}/listings",
                f"{self.base_url}/available-properties"
            ]
            
            for url in property_urls:
                try:
                    self.driver.get(url)
                    time.sleep(3)
                    return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Navigation to properties page failed: {e}")
            return False
    
    def navigate_to_tax_sales_page(self):
        """Navigate to tax sales page"""
        try:
            # Try direct navigation to tax sales
            tax_urls = [
                f"{self.base_url}/tax-sales",
                f"{self.base_url}/tax-auctions",
                f"{self.base_url}/county-auctions"
            ]
            
            for url in tax_urls:
                try:
                    self.driver.get(url)
                    time.sleep(3)
                    return True
                except:
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Navigation to tax sales page failed: {e}")
            return False
    
    def extract_auctions_from_page(self):
        """Extract auction information from current page"""
        try:
            # Wait for content to load
            time.sleep(3)
            
            # Get page source
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            
            # Try multiple extraction methods
            extraction_methods = [
                self.extract_auctions_by_cards,
                self.extract_auctions_by_table,
                self.extract_auctions_by_list,
                self.extract_auctions_by_json_ld,
                self.extract_auctions_by_script_tags
            ]
            
            for method in extraction_methods:
                try:
                    auctions = method(soup)
                    if auctions:
                        logger.info(f"Extracted {len(auctions)} auctions using {method.__name__}")
                        return auctions
                except Exception as e:
                    logger.debug(f"Extraction method {method.__name__} failed: {e}")
                    continue
            
            return []
            
        except Exception as e:
            logger.error(f"Failed to extract auctions from page: {e}")
            return []
    
    def extract_auctions_by_cards(self, soup):
        """Extract auctions from card-based layout"""
        auctions = []
        
        # Common card selectors
        card_selectors = [
            '.auction-card',
            '.property-card',
            '.listing-card',
            '.item-card',
            '[class*="card"]',
            '[class*="auction"]',
            '[class*="property"]',
            '[class*="listing"]'
        ]
        
        for selector in card_selectors:
            cards = soup.select(selector)
            if cards:
                logger.info(f"Found {len(cards)} cards with selector: {selector}")
                
                for card in cards:
                    auction = self.extract_auction_from_card(card)
                    if auction:
                        auctions.append(auction)
                
                if auctions:
                    break
        
        return auctions
    
    def extract_auction_from_card(self, card):
        """Extract auction information from a card element"""
        try:
            auction = {}
            
            # Extract title
            title_selectors = ['h1', 'h2', 'h3', 'h4', '.title', '.name', '[class*="title"]', '[class*="name"]']
            for selector in title_selectors:
                title_elem = card.select_one(selector)
                if title_elem and title_elem.get_text(strip=True):
                    auction['title'] = title_elem.get_text(strip=True)
                    break
            
            # Extract location
            location_selectors = ['.location', '.address', '.county', '[class*="location"]', '[class*="address"]']
            for selector in location_selectors:
                loc_elem = card.select_one(selector)
                if loc_elem and loc_elem.get_text(strip=True):
                    auction['location'] = loc_elem.get_text(strip=True)
                    break
            
            # Extract price
            price_selectors = ['.price', '.bid', '.amount', '[class*="price"]', '[class*="bid"]']
            for selector in price_selectors:
                price_elem = card.select_one(selector)
                if price_elem and price_elem.get_text(strip=True):
                    auction['price'] = price_elem.get_text(strip=True)
                    break
            
            # Extract link
            link_elem = card.find('a')
            if link_elem and link_elem.get('href'):
                auction['url'] = urljoin(self.base_url, link_elem.get('href'))
            
            # Extract ID from URL or data attributes
            if 'url' in auction:
                url_parts = auction['url'].split('/')
                if len(url_parts) > 1:
                    auction['auction_id'] = url_parts[-1]
            
            # Validate auction data
            if auction.get('title') or auction.get('location') or auction.get('auction_id'):
                return auction
                
        except Exception as e:
            logger.debug(f"Error extracting auction from card: {e}")
            
        return None
    
    def extract_auctions_by_table(self, soup):
        """Extract auctions from table layout"""
        auctions = []
        
        tables = soup.find_all('table')
        for table in tables:
            rows = table.find_all('tr')
            if len(rows) > 1:  # Has header and data rows
                for row in rows[1:]:  # Skip header
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        auction = self.extract_auction_from_table_row(cells)
                        if auction:
                            auctions.append(auction)
        
        return auctions
    
    def extract_auction_from_table_row(self, cells):
        """Extract auction information from table row"""
        try:
            auction = {}
            
            # Assume first cell is title/name, second is location, third is price, etc.
            if len(cells) > 0 and cells[0].get_text(strip=True):
                auction['title'] = cells[0].get_text(strip=True)
            
            if len(cells) > 1 and cells[1].get_text(strip=True):
                auction['location'] = cells[1].get_text(strip=True)
            
            if len(cells) > 2 and cells[2].get_text(strip=True):
                auction['price'] = cells[2].get_text(strip=True)
            
            # Look for links
            for cell in cells:
                link = cell.find('a')
                if link and link.get('href'):
                    auction['url'] = urljoin(self.base_url, link.get('href'))
                    break
            
            if auction.get('title') or auction.get('location'):
                return auction
                
        except Exception as e:
            logger.debug(f"Error extracting auction from table row: {e}")
            
        return None
    
    def extract_auctions_by_list(self, soup):
        """Extract auctions from list layout"""
        auctions = []
        
        # Look for list items
        list_selectors = ['li', '.list-item', '[class*="list"]']
        
        for selector in list_selectors:
            items = soup.select(selector)
            if items:
                for item in items:
                    auction = self.extract_auction_from_list_item(item)
                    if auction:
                        auctions.append(auction)
        
        return auctions
    
    def extract_auction_from_list_item(self, item):
        """Extract auction information from list item"""
        try:
            auction = {}
            
            # Extract text content
            text = item.get_text(strip=True)
            if text:
                # Try to parse structured text
                lines = text.split('\n')
                if len(lines) >= 2:
                    auction['title'] = lines[0]
                    auction['location'] = lines[1]
            
            # Look for links
            link = item.find('a')
            if link and link.get('href'):
                auction['url'] = urljoin(self.base_url, link.get('href'))
            
            if auction.get('title') or auction.get('location'):
                return auction
                
        except Exception as e:
            logger.debug(f"Error extracting auction from list item: {e}")
            
        return None
    
    def extract_auctions_by_json_ld(self, soup):
        """Extract auctions from JSON-LD structured data"""
        auctions = []
        
        # Look for JSON-LD scripts
        scripts = soup.find_all('script', type='application/ld+json')
        
        for script in scripts:
            try:
                data = json.loads(script.string)
                if isinstance(data, dict):
                    auction = self.extract_auction_from_json_ld(data)
                    if auction:
                        auctions.append(auction)
                elif isinstance(data, list):
                    for item in data:
                        auction = self.extract_auction_from_json_ld(item)
                        if auction:
                            auctions.append(auction)
            except:
                continue
        
        return auctions
    
    def extract_auction_from_json_ld(self, data):
        """Extract auction information from JSON-LD data"""
        try:
            auction = {}
            
            # Common JSON-LD fields
            if 'name' in data:
                auction['title'] = data['name']
            elif 'title' in data:
                auction['title'] = data['title']
            
            if 'location' in data:
                auction['location'] = data['location']
            elif 'address' in data:
                if isinstance(data['address'], dict):
                    parts = []
                    for key in ['addressLocality', 'addressRegion', 'addressCountry']:
                        if key in data['address']:
                            parts.append(data['address'][key])
                    auction['location'] = ', '.join(parts)
            
            if 'offers' in data and isinstance(data['offers'], dict):
                if 'price' in data['offers']:
                    auction['price'] = data['offers']['price']
            
            if 'url' in data:
                auction['url'] = data['url']
            
            if auction.get('title') or auction.get('location'):
                return auction
                
        except Exception as e:
            logger.debug(f"Error extracting auction from JSON-LD: {e}")
            
        return None
    
    def extract_auctions_by_script_tags(self, soup):
        """Extract auctions from script tags containing data"""
        auctions = []
        
        # Look for script tags that might contain auction data
        scripts = soup.find_all('script')
        
        for script in scripts:
            if script.string:
                content = script.string
                
                # Look for common patterns
                patterns = [
                    r'var\s+auctions\s*=\s*(\[.*?\]);',
                    r'var\s+properties\s*=\s*(\[.*?\]);',
                    r'var\s+listings\s*=\s*(\[.*?\]);',
                    r'auctions:\s*(\[.*?\])',
                    r'properties:\s*(\[.*?\])',
                    r'listings:\s*(\[.*?\])'
                ]
                
                for pattern in patterns:
                    matches = re.findall(pattern, content, re.DOTALL)
                    for match in matches:
                        try:
                            data = json.loads(match)
                            if isinstance(data, list):
                                for item in data:
                                    auction = self.extract_auction_info(item)
                                    if auction:
                                        auctions.append(auction)
                        except:
                            continue
        
        return auctions
    
    def find_auctions_network(self):
        """Monitor network requests to find auction data"""
        logger.info("Attempting to find auctions via network monitoring...")
        
        try:
            if not self.setup_driver():
                return []
            
            # Enable network monitoring
            self.driver.execute_cdp_cmd('Network.enable', {})
            
            # Navigate to main page
            self.driver.get(self.base_url)
            time.sleep(5)
            
            # Handle cookie consent
            self.handle_cookie_consent()
            
            # Get network logs
            logs = self.driver.get_log('performance')
            
            auctions = []
            for log in logs:
                try:
                    message = json.loads(log['message'])
                    if 'message' in message and message['message']['method'] == 'Network.responseReceived':
                        response = message['message']['params']['response']
                        url = response['url']
                        
                        # Look for API responses
                        if any(keyword in url.lower() for keyword in ['api', 'auction', 'property', 'search']):
                            try:
                                # Try to get response body
                                request_id = message['message']['params']['requestId']
                                response_body = self.driver.execute_cdp_cmd('Network.getResponseBody', {'requestId': request_id})
                                
                                if response_body and 'body' in response_body:
                                    data = json.loads(response_body['body'])
                                    api_auctions = self.parse_api_response(data, url)
                                    auctions.extend(api_auctions)
                            except:
                                continue
                                
                except:
                    continue
            
            return auctions
            
        except Exception as e:
            logger.error(f"Network monitoring failed: {e}")
            return []
        finally:
            if self.driver:
                self.driver.quit()
    
    def find_all_auctions(self):
        """Find auctions using all available methods"""
        logger.info("Starting comprehensive auction search...")
        
        all_auctions = []
        
        # Method 1: API calls
        logger.info("Method 1: API calls")
        api_auctions = self.find_auctions_api()
        if api_auctions:
            all_auctions.extend(api_auctions)
            logger.info(f"API method found {len(api_auctions)} auctions")
        
        # Method 2: Browser automation
        if not all_auctions:
            logger.info("Method 2: Browser automation")
            browser_auctions = self.find_auctions_browser()
            if browser_auctions:
                all_auctions.extend(browser_auctions)
                logger.info(f"Browser method found {len(browser_auctions)} auctions")
        
        # Method 3: Network monitoring
        if not all_auctions:
            logger.info("Method 3: Network monitoring")
            network_auctions = self.find_auctions_network()
            if network_auctions:
                all_auctions.extend(network_auctions)
                logger.info(f"Network method found {len(network_auctions)} auctions")
        
        # Remove duplicates
        unique_auctions = []
        seen_ids = set()
        
        for auction in all_auctions:
            auction_id = auction.get('auction_id') or auction.get('url') or auction.get('title', '')
            if auction_id not in seen_ids:
                seen_ids.add(auction_id)
                unique_auctions.append(auction)
        
        logger.info(f"Total unique auctions found: {len(unique_auctions)}")
        return unique_auctions
    
    def send_email_alert(self, auctions, email_config):
        """Send email alert with auction information"""
        try:
            if not auctions:
                logger.info("No auctions to send in email alert")
                return
            
            msg = MIMEMultipart()
            msg['From'] = email_config['sender_email']
            msg['To'] = email_config['recipient_email']
            msg['Subject'] = f"Bid4Assets Auction Alert - {len(auctions)} New Auctions Found"
            
            # Create email body
            body = f"""
            <html>
            <body>
            <h2>Bid4Assets Auction Alert</h2>
            <p>Found {len(auctions)} new auctions:</p>
            <br>
            """
            
            for i, auction in enumerate(auctions, 1):
                body += f"""
                <h3>Auction {i}</h3>
                <ul>
                """
                
                if auction.get('title'):
                    body += f"<li><strong>Title:</strong> {auction['title']}</li>"
                
                if auction.get('location'):
                    body += f"<li><strong>Location:</strong> {auction['location']}</li>"
                
                if auction.get('price'):
                    body += f"<li><strong>Price:</strong> {auction['price']}</li>"
                
                if auction.get('end_date'):
                    body += f"<li><strong>End Date:</strong> {auction['end_date']}</li>"
                
                if auction.get('url'):
                    body += f"<li><strong>Link:</strong> <a href='{auction['url']}'>{auction['url']}</a></li>"
                
                body += "</ul><br>"
            
            body += """
            <p>Check the website for more details: <a href='https://www.bid4assets.com'>Bid4Assets</a></p>
            <br>
            <p>This alert was generated automatically by the Bid4Assets scraper.</p>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Send email
            with smtplib.SMTP(email_config['smtp_server'], email_config['smtp_port']) as server:
                if email_config.get('use_tls', True):
                    server.starttls()
                server.login(email_config['sender_email'], email_config['sender_password'])
                server.send_message(msg)
            
            logger.info(f"Email alert sent successfully to {email_config['recipient_email']}")
            
        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
    
    def run_monitoring(self, email_config, check_interval=3600):
        """Run continuous monitoring with email alerts"""
        logger.info("Starting continuous monitoring...")
        
        while True:
            try:
                logger.info("Starting auction search...")
                auctions = self.find_all_auctions()
                
                if auctions:
                    logger.info(f"Found {len(auctions)} auctions")
                    self.send_email_alert(auctions, email_config)
                else:
                    logger.info("No auctions found in this search")
                
                logger.info(f"Waiting {check_interval} seconds until next check...")
                time.sleep(check_interval)
                
            except KeyboardInterrupt:
                logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(300)  # Wait 5 minutes before retrying
    
    def interactive_search(self):
        """Interactive search for current auctions"""
        logger.info("Starting interactive auction search...")
        
        auctions = self.find_all_auctions()
        
        if not auctions:
            print("\n❌ No auctions found. This could be due to:")
            print("   - No current auctions available")
            print("   - Website structure changes")
            print("   - Access restrictions")
            print("   - Network connectivity issues")
            return
        
        print(f"\n✅ Found {len(auctions)} auctions:")
        print("=" * 80)
        
        for i, auction in enumerate(auctions, 1):
            print(f"\n🏠 Auction {i}:")
            print("-" * 40)
            
            if auction.get('title'):
                print(f"Title: {auction['title']}")
            
            if auction.get('location'):
                print(f"Location: {auction['location']}")
            
            if auction.get('price'):
                print(f"Price: {auction['price']}")
            
            if auction.get('end_date'):
                print(f"End Date: {auction['end_date']}")
            
            if auction.get('auction_id'):
                print(f"Auction ID: {auction['auction_id']}")
            
            if auction.get('url'):
                print(f"URL: {auction['url']}")
            
            if auction.get('status'):
                print(f"Status: {auction['status']}")
        
        print("\n" + "=" * 80)
        print("💡 Tip: Check the individual URLs for more detailed information")

def main():
    """Main function with menu interface"""
    print("🏛️  Bid4Assets County Tax Auction Scraper")
    print("=" * 50)
    
    # Email configuration
    email_config = {
        'sender_email': os.getenv('SENDER_EMAIL', ''),
        'sender_password': os.getenv('SENDER_PASSWORD', ''),
        'recipient_email': os.getenv('RECIPIENT_EMAIL', ''),
        'smtp_server': os.getenv('SMTP_SERVER', 'smtp.gmail.com'),
        'smtp_port': int(os.getenv('SMTP_PORT', '587')),
        'use_tls': True
    }
    
    # Proxy configuration
    use_proxy = os.getenv('USE_PROXY', 'false').lower() == 'true'
    proxy_list = []
    
    if use_proxy:
        proxy_env = os.getenv('PROXY_LIST', '')
        if proxy_env:
            proxy_list = [p.strip() for p in proxy_env.split(',') if p.strip()]
    
    # Initialize scraper
    scraper = Bid4AssetsScraper(use_proxy=use_proxy, proxy_list=proxy_list)
    
    while True:
        print("\n📋 Menu Options:")
        print("1. 🔍 Search for current auctions (Interactive)")
        print("2. 📧 Start monitoring with email alerts")
        print("3. ⚙️  Configure email settings")
        print("4. 🔧 Configure proxy settings")
        print("5. 📊 View scraper status")
        print("6. ❌ Exit")
        
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == '1':
            print("\n🔍 Searching for current auctions...")
            scraper.interactive_search()
            
        elif choice == '2':
            if not email_config['sender_email'] or not email_config['recipient_email']:
                print("\n❌ Email configuration required. Please configure email settings first.")
                continue
            
            interval = input("\nEnter check interval in hours (default: 1): ").strip()
            try:
                interval = int(interval) * 3600 if interval else 3600
            except ValueError:
                interval = 3600
            
            print(f"\n📧 Starting monitoring with {interval//3600} hour intervals...")
            print("Press Ctrl+C to stop monitoring")
            
            try:
                scraper.run_monitoring(email_config, interval)
            except KeyboardInterrupt:
                print("\n⏹️  Monitoring stopped")
                
        elif choice == '3':
            print("\n📧 Email Configuration:")
            email_config['sender_email'] = input("Sender email: ").strip()
            email_config['sender_password'] = input("Sender password: ").strip()
            email_config['recipient_email'] = input("Recipient email: ").strip()
            email_config['smtp_server'] = input("SMTP server (default: smtp.gmail.com): ").strip() or 'smtp.gmail.com'
            email_config['smtp_port'] = int(input("SMTP port (default: 587): ").strip() or '587')
            
            print("✅ Email configuration updated")
            
        elif choice == '4':
            print("\n🔧 Proxy Configuration:")
            use_proxy = input("Use proxy? (y/n): ").strip().lower() == 'y'
            
            if use_proxy:
                proxy_input = input("Enter proxy list (comma-separated): ").strip()
                proxy_list = [p.strip() for p in proxy_input.split(',') if p.strip()]
                scraper.use_proxy = True
                scraper.proxy_list = proxy_list
                print(f"✅ Proxy configuration updated with {len(proxy_list)} proxies")
            else:
                scraper.use_proxy = False
                scraper.proxy_list = []
                print("✅ Proxy disabled")
                
        elif choice == '5':
            print("\n📊 Scraper Status:")
            print(f"Proxy enabled: {scraper.use_proxy}")
            print(f"Proxy count: {len(scraper.proxy_list)}")
            print(f"Email configured: {bool(email_config['sender_email'] and email_config['recipient_email'])}")
            print(f"Current proxy: {scraper.current_proxy or 'None'}")
            
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
            
        else:
            print("\n❌ Invalid choice. Please enter 1-6.")

if __name__ == "__main__":
    main() 