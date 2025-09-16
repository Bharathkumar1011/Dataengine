"""
Investor Data Scraper Configuration
Defines data sources and scraping targets for investor information
"""

# Free Legal Data Sources for Investor Information
INVESTOR_DATA_SOURCES = {
    # Public databases and APIs
    "openvc": {
        "url": "https://openvc.app/investors",
        "type": "html_scraping",
        "description": "Community-maintained investor database",
        "data_fields": ["name", "firm", "focus", "stage", "location", "website"]
    },
    
    "growjo": {
        "url": "https://growjo.com",
        "api_url": "https://growjo.com/api",
        "type": "api_and_scraping",
        "description": "Company and investor growth data",
        "data_fields": ["company_name", "funding", "investors", "valuation", "employees"]
    },
    
    "crunchbase_free": {
        "url": "https://www.crunchbase.com/discover/investors",
        "type": "html_scraping",
        "description": "Public investor profiles (free tier)",
        "data_fields": ["investor_name", "investments", "sectors", "location"]
    },
    
    # SEC EDGAR Database
    "sec_edgar": {
        "url": "https://www.sec.gov/edgar/searchedgar/companysearch.html",
        "type": "api",
        "description": "SEC filings for investment firms",
        "data_fields": ["filing_data", "investment_positions", "fund_info"]
    },
    
    # Financial data APIs
    "alpha_vantage": {
        "api_url": "https://www.alphavantage.co/query",
        "type": "api",
        "description": "Free financial data API",
        "data_fields": ["company_overview", "earnings", "fundamentals"]
    }
}

# News Sources for Investor Intelligence
NEWS_SOURCES = {
    "techcrunch": {
        "url": "https://techcrunch.com/category/venture/",
        "rss_feed": "http://feeds.feedburner.com/TechCrunch/",
        "description": "Venture capital and startup funding news"
    },
    
    "venturebeat": {
        "url": "https://venturebeat.com/",
        "rss_feed": "https://venturebeat.com/feed/",
        "description": "Technology and venture funding news"
    },
    
    "economic_times": {
        "url": "https://economictimes.indiatimes.com/markets/",
        "rss_feed": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
        "description": "Indian market and investment news"
    },
    
    "mint": {
        "url": "https://www.livemint.com/market/",
        "rss_feed": "https://www.livemint.com/rss/market",
        "description": "Indian financial markets and investment news"
    },
    
    "business_standard": {
        "url": "https://www.business-standard.com/markets/",
        "rss_feed": "https://www.business-standard.com/rss/markets-106.rss",
        "description": "Business and investment news"
    },
    
    "dealstreetasia": {
        "url": "https://www.dealstreetasia.com/",
        "rss_feed": "https://www.dealstreetasia.com/feed/",
        "description": "Asian startup and VC news"
    }
}

# Feature extraction mappings
INVESTOR_FEATURES = [
    "Ticket Size",
    "Stage Fit (early / mid / late growth)",
    "Sector Focus",
    "Past Investments in Similar Sectors/Models",
    "Bolt-on Potential with Portfolio",
    "Fund Lifecycle & Dry Powder Availability",
    "Fund Mandate Constraints (geo, structure, cheque size flexibility)",
    "Partner Expertise / Relationships",
    "Exit Track Record in India (sector or stage relevant)",
    "Value-add Model (capital vs operational/strategic support)",
    "Recent Activity (fundraise, hiring, sector push, new deals)",
    "Surrogate Signals (co-investors, awards, thought leadership)",
    "Reputation / Past Experiences in India"
]

# Scraping configuration
SCRAPING_CONFIG = {
    "request_delay": 1,  # seconds between requests
    "timeout": 30,  # request timeout
    "max_retries": 3,
    "headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
}