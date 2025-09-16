"""
Investor News Scraper
Scrapes news articles about investors and funding from multiple sources
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import feedparser
import time
import logging
from datetime import datetime, timedelta
import re
from urllib.parse import urljoin
import os
from dotenv import load_dotenv
from config import NEWS_SOURCES, SCRAPING_CONFIG

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class InvestorNewsScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(SCRAPING_CONFIG['headers'])
        self.news_data = []
    
    def scrape_techcrunch_news(self):
        """Scrape TechCrunch venture/funding news"""
        logger.info("Scraping TechCrunch venture news...")
        
        try:
            # Use RSS feed for better structure
            feed_url = NEWS_SOURCES['techcrunch']['rss_feed']
            feed = feedparser.parse(feed_url)
            
            for entry in feed.entries[:20]:  # Get latest 20 articles
                article = {
                    'title': entry.title,
                    'url': entry.link,
                    'published_date': entry.published if hasattr(entry, 'published') else '',
                    'summary': entry.summary if hasattr(entry, 'summary') else '',
                    'source': 'TechCrunch',
                    'category': 'Venture/Funding'
                }
                
                # Extract additional content from the full article
                try:
                    response = self.session.get(entry.link, timeout=SCRAPING_CONFIG['timeout'])
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Extract article content
                    content_elem = soup.find(['div', 'article'], class_=['post-content', 'entry-content', 'article-content'])
                    if content_elem:
                        article['content'] = content_elem.get_text(strip=True)[:1000]  # First 1000 chars
                    
                    # Extract investor mentions
                    investors = self.extract_investor_mentions(article.get('content', '') + ' ' + article.get('summary', ''))
                    article['investors_mentioned'] = ', '.join(investors)
                    
                except Exception as e:
                    logger.warning(f"Error extracting full content from {entry.link}: {str(e)}")
                
                article['scraped_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                self.news_data.append(article)
                
                time.sleep(SCRAPING_CONFIG['request_delay'])
            
            logger.info(f"Scraped {len(feed.entries[:20])} articles from TechCrunch")
            
        except Exception as e:
            logger.error(f"Error scraping TechCrunch: {str(e)}")
    
    def scrape_venturebeat_news(self):
        """Scrape VentureBeat funding news"""
        logger.info("Scraping VentureBeat news...")
        
        try:
            feed_url = NEWS_SOURCES['venturebeat']['rss_feed']
            feed = feedparser.parse(feed_url)
            
            for entry in feed.entries[:15]:  # Get latest 15 articles
                article = {
                    'title': entry.title,
                    'url': entry.link,
                    'published_date': entry.published if hasattr(entry, 'published') else '',
                    'summary': entry.summary if hasattr(entry, 'summary') else '',
                    'source': 'VentureBeat',
                    'category': 'Technology/Funding'
                }
                
                # Extract investor mentions
                investors = self.extract_investor_mentions(article.get('summary', ''))
                article['investors_mentioned'] = ', '.join(investors)
                
                article['scraped_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                self.news_data.append(article)
            
            logger.info(f"Scraped {len(feed.entries[:15])} articles from VentureBeat")
            
        except Exception as e:
            logger.error(f"Error scraping VentureBeat: {str(e)}")
    
    def scrape_economic_times_news(self):
        """Scrape Economic Times market/investment news"""
        logger.info("Scraping Economic Times news...")
        
        try:
            feed_url = NEWS_SOURCES['economic_times']['rss_feed']
            feed = feedparser.parse(feed_url)
            
            for entry in feed.entries[:20]:
                article = {
                    'title': entry.title,
                    'url': entry.link,
                    'published_date': entry.published if hasattr(entry, 'published') else '',
                    'summary': entry.summary if hasattr(entry, 'summary') else '',
                    'source': 'Economic Times',
                    'category': 'Market/Investment'
                }
                
                # Extract investor mentions
                investors = self.extract_investor_mentions(article.get('title', '') + ' ' + article.get('summary', ''))
                article['investors_mentioned'] = ', '.join(investors)
                
                article['scraped_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                self.news_data.append(article)
            
            logger.info(f"Scraped {len(feed.entries[:20])} articles from Economic Times")
            
        except Exception as e:
            logger.error(f"Error scraping Economic Times: {str(e)}")
    
    def scrape_dealstreetasia_news(self):
        """Scrape DealStreetAsia news"""
        logger.info("Scraping DealStreetAsia news...")
        
        try:
            # Try RSS feed first
            if 'rss_feed' in NEWS_SOURCES['dealstreetasia']:
                feed_url = NEWS_SOURCES['dealstreetasia']['rss_feed']
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:15]:
                    article = {
                        'title': entry.title,
                        'url': entry.link,
                        'published_date': entry.published if hasattr(entry, 'published') else '',
                        'summary': entry.summary if hasattr(entry, 'summary') else '',
                        'source': 'DealStreetAsia',
                        'category': 'Asian VC/PE'
                    }
                    
                    # Extract investor mentions
                    investors = self.extract_investor_mentions(article.get('title', '') + ' ' + article.get('summary', ''))
                    article['investors_mentioned'] = ', '.join(investors)
                    
                    article['scraped_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    self.news_data.append(article)
                
                logger.info(f"Scraped {len(feed.entries[:15])} articles from DealStreetAsia")
            
        except Exception as e:
            logger.error(f"Error scraping DealStreetAsia: {str(e)}")
    
    def extract_investor_mentions(self, text):
        """Extract potential investor names from text using regex patterns"""
        if not text:
            return []
        
        # Common investor/VC firm patterns
        investor_patterns = [
            r'([A-Z][a-zA-Z\s&]+(?:Ventures?|Capital|Partners?|Investments?|Fund|VC|LP|Group))',
            r'([A-Z][a-zA-Z\s&]+(?:led|invested|funding|round|backed))',
            r'(Sequoia|Accel|Andreessen|Kleiner|Greylock|Benchmark|NEA|GV|Intel Capital)',
            r'([A-Z][a-zA-Z]+\s+[A-Z][a-zA-Z]+(?:\s+Ventures?|\s+Capital|\s+Partners?))'
        ]
        
        investors = set()
        text_lower = text.lower()
        
        # Look for specific VC/investor keywords
        investor_keywords = [
            'venture capital', 'private equity', 'angel investor', 'seed fund',
            'series a', 'series b', 'series c', 'funding round', 'investment'
        ]
        
        if any(keyword in text_lower for keyword in investor_keywords):
            for pattern in investor_patterns:
                matches = re.findall(pattern, text, re.IGNORECASE)
                for match in matches:
                    if len(match.strip()) > 3 and len(match.strip()) < 50:
                        investors.add(match.strip())
        
        return list(investors)[:5]  # Return max 5 investors per article
    
    def scrape_all_news_sources(self):
        """Scrape all configured news sources"""
        logger.info("Starting news scraping from all sources...")
        
        self.scrape_techcrunch_news()
        time.sleep(2)  # Brief pause between sources
        
        self.scrape_venturebeat_news()
        time.sleep(2)
        
        self.scrape_economic_times_news()
        time.sleep(2)
        
        self.scrape_dealstreetasia_news()
        
        logger.info(f"Total news articles scraped: {len(self.news_data)}")
        return self.news_data
    
    def save_to_excel(self, filename="investor_news.xlsx"):
        """Save scraped news data to Excel file"""
        if not self.news_data:
            logger.warning("No news data to save")
            return
        
        try:
            df = pd.DataFrame(self.news_data)
            
            # Clean data
            df = df.fillna('')
            df['published_date'] = pd.to_datetime(df['published_date'], errors='coerce')
            
            # Create Excel writer with multiple sheets
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # All news sheet
                df.to_excel(writer, sheet_name='All_News', index=False)
                
                # Source-wise sheets
                for source in df['source'].unique():
                    if pd.notna(source):
                        source_df = df[df['source'] == source]
                        source_df.to_excel(writer, sheet_name=f'{source}_News', index=False)
                
                # Recent news (last 7 days)
                recent_df = df[df['published_date'] >= (datetime.now() - timedelta(days=7))]
                if not recent_df.empty:
                    recent_df.to_excel(writer, sheet_name='Recent_News', index=False)
            
            logger.info(f"News data saved to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error saving news to Excel: {str(e)}")
            return None

def main():
    """Main execution function"""
    scraper = InvestorNewsScraper()
    
    # Scrape all news sources
    news_data = scraper.scrape_all_news_sources()
    
    # Save to Excel
    if news_data:
        excel_file = scraper.save_to_excel()
        print(f"News data saved to: {excel_file}")
        print(f"Total articles: {len(news_data)}")
        
        # Display sample data
        if len(news_data) > 0:
            print("\nSample news data:")
            sample_df = pd.DataFrame(news_data[:3])
            print(sample_df[['title', 'source', 'investors_mentioned']])
    else:
        print("No news data scraped")

if __name__ == "__main__":
    main()