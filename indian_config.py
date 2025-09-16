"""
India-Specific Investor Data Configuration
Modified config.py for Indian investor focus
"""

# India-Focused Data Sources
INDIAN_INVESTOR_SOURCES = {
    "indian_startup_ecosystem": {
        "url": "https://www.startupindia.gov.in/content/sih/en/search.html?for=investors",
        "type": "html_scraping",
        "description": "Government startup India investor database",
        "data_fields": ["name", "firm", "focus", "stage", "location"]
    },
    
    "tracxn_india": {
        "url": "https://tracxn.com/explore/Investors/India",
        "type": "html_scraping", 
        "description": "Indian investor profiles on Tracxn",
        "data_fields": ["investor_name", "investments", "sectors", "location"]
    },
    
    "vccircle_investors": {
        "url": "https://www.vccircle.com/investors",
        "type": "html_scraping",
        "description": "VCCircle Indian investor database",
        "data_fields": ["name", "firm", "portfolio", "deals"]
    },
    
    "yourstory_investors": {
        "url": "https://yourstory.com/companies/investors",
        "type": "html_scraping", 
        "description": "YourStory Indian investor profiles",
        "data_fields": ["name", "description", "investments", "focus"]
    }
}

# India-Focused News Sources
INDIAN_NEWS_SOURCES = {
    "economic_times_startup": {
        "url": "https://economictimes.indiatimes.com/small-biz/startups/",
        "rss_feed": "https://economictimes.indiatimes.com/small-biz/startups/rssfeeds/11989999.cms",
        "description": "ET startup and VC news"
    },
    
    "mint_companies": {
        "url": "https://www.livemint.com/companies/",
        "rss_feed": "https://www.livemint.com/rss/companies", 
        "description": "Mint companies and funding news"
    },
    
    "vccircle": {
        "url": "https://www.vccircle.com/",
        "rss_feed": "https://www.vccircle.com/feed/",
        "description": "VCCircle Indian PE/VC news"
    },
    
    "inc42": {
        "url": "https://inc42.com/",
        "rss_feed": "https://inc42.com/feed/",
        "description": "Inc42 startup ecosystem news"
    },
    
    "yourstory": {
        "url": "https://yourstory.com/",
        "rss_feed": "https://yourstory.com/feed",
        "description": "YourStory startup and investor news"
    },
    
    "entrackr": {
        "url": "https://entrackr.com/",
        "rss_feed": "https://entrackr.com/feed/",
        "description": "Entrackr Indian startup news"
    }
}

# Indian Geographic Keywords for Filtering
INDIAN_KEYWORDS = [
    "india", "indian", "mumbai", "bangalore", "delhi", "hyderabad", 
    "chennai", "pune", "kolkata", "ahmedabad", "gurgaon", "noida",
    "bengaluru", "new delhi", "ncr", "maharashtra", "karnataka",
    "tamil nadu", "gujarat", "west bengal", "telangana"
]

# Indian VC/PE Firm Keywords
INDIAN_VC_KEYWORDS = [
    "sequoia india", "accel india", "kalaari", "blume ventures",
    "matrix partners india", "lightspeed india", "nexus venture",
    "saif partners", "elevation capital", "steadview", "warburg pincus india",
    "carlyle india", "kkr india", "general atlantic india", "tiger global india"
]