"""
Indian Investor Data Scraper
Modified version focusing specifically on Indian investors and ecosystem
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import logging
import re
from urllib.parse import urljoin
import os
from dotenv import load_dotenv
from indian_config import INDIAN_INVESTOR_SOURCES, INDIAN_KEYWORDS, INDIAN_VC_KEYWORDS

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class IndianInvestorScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.investor_data = []
    
    def is_indian_investor(self, text):
        """Check if investor/text is related to India"""
        if not text:
            return False
        
        text_lower = str(text).lower()
        
        # Check for Indian keywords
        indian_score = sum(1 for keyword in INDIAN_KEYWORDS if keyword in text_lower)
        vc_score = sum(1 for keyword in INDIAN_VC_KEYWORDS if keyword in text_lower)
        
        return indian_score > 0 or vc_score > 0
    
    def scrape_startup_india_investors(self):
        """Scrape from Startup India government portal"""
        logger.info("Scraping Startup India investor database...")
        
        try:
            base_url = "https://www.startupindia.gov.in"
            search_url = f"{base_url}/content/sih/en/search.html?for=investors"
            
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for investor cards/listings
            investor_cards = soup.find_all(['div', 'article'], class_=['investor', 'card', 'profile'])
            
            for card in investor_cards:
                investor = {}
                
                # Extract name
                name_elem = card.find(['h2', 'h3', 'h4', 'a'])
                if name_elem:
                    investor['name'] = name_elem.get_text(strip=True)
                
                # Extract description/details
                desc_elem = card.find(['p', 'div'], class_=['description', 'details', 'summary'])
                if desc_elem:
                    investor['description'] = desc_elem.get_text(strip=True)
                
                # Extract location (should be Indian)
                location_elem = card.find(['span', 'div'], class_=['location', 'address', 'city'])
                if location_elem:
                    investor['location'] = location_elem.get_text(strip=True)
                
                if investor.get('name'):
                    investor['source'] = 'Startup India'
                    investor['country'] = 'India'
                    investor['scraped_date'] = pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                    self.investor_data.append(investor)
            
            logger.info(f"Scraped {len(investor_cards)} investors from Startup India")
            
        except Exception as e:
            logger.error(f"Error scraping Startup India: {str(e)}")
        
        time.sleep(2)
    
    def scrape_vccircle_investors(self):
        """Scrape VCCircle for Indian investors"""
        logger.info("Scraping VCCircle investors...")
        
        try:
            url = "https://www.vccircle.com/investors"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for investor profiles
            investor_elements = soup.find_all(['div', 'article'], class_=['investor-profile', 'investor-card', 'listing'])
            
            for elem in investor_elements:
                investor = {}
                
                # Name
                name_elem = elem.find(['h2', 'h3', 'a'], class_=['title', 'name', 'investor-name'])
                if name_elem:
                    investor['name'] = name_elem.get_text(strip=True)
                
                # Firm
                firm_elem = elem.find(['span', 'div'], class_=['firm', 'company', 'organization'])
                if firm_elem:
                    investor['firm'] = firm_elem.get_text(strip=True)
                
                # Investment focus
                focus_elem = elem.find(['span', 'div'], class_=['focus', 'sector', 'investment-areas'])
                if focus_elem:
                    investor['investment_focus'] = focus_elem.get_text(strip=True)
                
                # Portfolio/deals
                deals_elem = elem.find(['span', 'div'], class_=['deals', 'investments', 'portfolio'])
                if deals_elem:
                    investor['deals'] = deals_elem.get_text(strip=True)
                
                if investor.get('name'):
                    investor['source'] = 'VCCircle'
                    investor['country'] = 'India'
                    investor['scraped_date'] = pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                    self.investor_data.append(investor)
            
            logger.info(f"Scraped investors from VCCircle")
            
        except Exception as e:
            logger.error(f"Error scraping VCCircle: {str(e)}")
        
        time.sleep(2)
    
    def scrape_yourstory_investors(self):
        """Scrape YourStory for Indian investor profiles"""
        logger.info("Scraping YourStory investors...")
        
        try:
            url = "https://yourstory.com/companies/investors"
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for investor listings
            investor_cards = soup.find_all(['div', 'article'], class_=['company-card', 'investor-card'])
            
            for card in investor_cards:
                investor = {}
                
                # Name/Title
                title_elem = card.find(['h3', 'h4', 'a'], class_=['title', 'name', 'company-name'])
                if title_elem:
                    investor['name'] = title_elem.get_text(strip=True)
                
                # Description
                desc_elem = card.find(['p', 'div'], class_=['description', 'summary'])
                if desc_elem:
                    investor['description'] = desc_elem.get_text(strip=True)[:500]
                
                # Category/Focus
                category_elem = card.find(['span', 'div'], class_=['category', 'tags', 'sectors'])
                if category_elem:
                    investor['sectors'] = category_elem.get_text(strip=True)
                
                if investor.get('name') and self.is_indian_investor(investor.get('description', '') + ' ' + investor.get('name', '')):
                    investor['source'] = 'YourStory'
                    investor['country'] = 'India'
                    investor['scraped_date'] = pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                    self.investor_data.append(investor)
            
            logger.info(f"Scraped investors from YourStory")
            
        except Exception as e:
            logger.error(f"Error scraping YourStory: {str(e)}")
        
        time.sleep(2)
    
    def filter_global_data_for_india(self):
        """Filter existing global scraped data for Indian investors"""
        logger.info("Filtering global data for Indian investors...")
        
        # This would filter any existing data from the original scraper
        try:
            # Load global data if it exists
            if os.path.exists('investor_data.xlsx'):
                global_df = pd.read_excel('investor_data.xlsx')
                
                indian_investors = []
                for _, row in global_df.iterrows():
                    # Combine text fields for analysis
                    text_data = ' '.join([
                        str(row.get('name', '')),
                        str(row.get('firm', '')), 
                        str(row.get('location', '')),
                        str(row.get('description', '')),
                        str(row.get('focus', ''))
                    ])
                    
                    if self.is_indian_investor(text_data):
                        investor = row.to_dict()
                        investor['filtered_as'] = 'Indian Investor'
                        indian_investors.append(investor)
                
                self.investor_data.extend(indian_investors)
                logger.info(f"Filtered {len(indian_investors)} Indian investors from global data")
        
        except Exception as e:
            logger.error(f"Error filtering global data: {str(e)}")
    
    def scrape_all_indian_sources(self):
        """Scrape all Indian investor sources"""
        logger.info("Starting Indian investor data scraping...")
        
        # Scrape Indian-specific sources
        self.scrape_startup_india_investors()
        self.scrape_vccircle_investors() 
        self.scrape_yourstory_investors()
        
        # Filter any existing global data
        self.filter_global_data_for_india()
        
        # Remove duplicates based on name/firm
        seen = set()
        unique_data = []
        for investor in self.investor_data:
            identifier = f"{investor.get('name', '')}-{investor.get('firm', '')}".lower()
            if identifier not in seen:
                seen.add(identifier)
                unique_data.append(investor)
        
        self.investor_data = unique_data
        logger.info(f"Total unique Indian investors: {len(self.investor_data)}")
        
        return self.investor_data
    
    def save_to_excel(self, filename="indian_investor_data.xlsx"):
        """Save Indian investor data to Excel"""
        if not self.investor_data:
            logger.warning("No Indian investor data to save")
            return
        
        try:
            df = pd.DataFrame(self.investor_data)
            df = df.fillna('')
            
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # Main sheet
                df.to_excel(writer, sheet_name='Indian_Investors', index=False)
                
                # Source-wise sheets
                for source in df['source'].unique():
                    if pd.notna(source):
                        source_df = df[df['source'] == source]
                        sheet_name = f"{source.replace(' ', '_')}_Data"
                        source_df.to_excel(writer, sheet_name=sheet_name, index=False)
                
                # Add summary sheet
                summary_data = {
                    'Metric': ['Total Investors', 'Sources Used', 'Latest Update'],
                    'Value': [len(df), df['source'].nunique(), pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            logger.info(f"Indian investor data saved to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error saving Indian investor data: {str(e)}")
            return None

def main():
    """Main execution for Indian investor scraping"""
    print("🇮🇳 INDIAN INVESTOR DATA SCRAPER")
    print("=" * 50)
    
    scraper = IndianInvestorScraper()
    
    # Scrape Indian sources
    data = scraper.scrape_all_indian_sources()
    
    if data:
        # Save data
        excel_file = scraper.save_to_excel()
        
        print(f"\n✅ SCRAPING COMPLETED")
        print(f"📊 Total Indian Investors: {len(data)}")
        print(f"💾 Data saved to: {excel_file}")
        
        # Show sample
        df = pd.DataFrame(data)
        print(f"\n📈 Sources breakdown:")
        print(df['source'].value_counts())
        
        print(f"\n🏢 Sample investors:")
        for i, investor in enumerate(data[:3]):
            print(f"{i+1}. {investor.get('name', 'N/A')} - {investor.get('firm', 'N/A')} ({investor.get('source', 'N/A')})")
    
    else:
        print("❌ No Indian investor data scraped")

if __name__ == "__main__":
    main()