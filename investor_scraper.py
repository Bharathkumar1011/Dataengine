"""
Investor Data Web Scraper
Scrapes investor data from multiple free legal sources
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import logging
from urllib.parse import urljoin, urlparse
import json
import os
from dotenv import load_dotenv
from config import INVESTOR_DATA_SOURCES, SCRAPING_CONFIG

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class InvestorDataScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(SCRAPING_CONFIG['headers'])
        self.investor_data = []
        
    def scrape_openvc_investors(self):
        """Scrape investor data from OpenVC"""
        logger.info("Scraping OpenVC investor data...")
        
        try:
            url = INVESTOR_DATA_SOURCES['openvc']['url']
            response = self.session.get(url, timeout=SCRAPING_CONFIG['timeout'])
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find investor cards/profiles
            investor_cards = soup.find_all('div', class_=['investor-card', 'investor-profile', 'card'])
            
            for card in investor_cards:
                investor = {}
                
                # Extract investor name
                name_elem = card.find(['h2', 'h3', 'h4'], class_=['name', 'investor-name', 'title'])
                if name_elem:
                    investor['name'] = name_elem.get_text(strip=True)
                
                # Extract firm name
                firm_elem = card.find(['span', 'div'], class_=['firm', 'company'])
                if firm_elem:
                    investor['firm'] = firm_elem.get_text(strip=True)
                
                # Extract focus/sector
                focus_elem = card.find(['span', 'div'], class_=['focus', 'sector', 'industry'])
                if focus_elem:
                    investor['focus'] = focus_elem.get_text(strip=True)
                
                # Extract stage
                stage_elem = card.find(['span', 'div'], class_=['stage', 'investment-stage'])
                if stage_elem:
                    investor['stage'] = stage_elem.get_text(strip=True)
                
                # Extract location
                location_elem = card.find(['span', 'div'], class_=['location', 'city', 'geography'])
                if location_elem:
                    investor['location'] = location_elem.get_text(strip=True)
                
                # Extract website/contact
                website_elem = card.find('a', href=True)
                if website_elem and website_elem.get('href'):
                    investor['website'] = website_elem['href']
                
                if investor.get('name'):  # Only add if we have a name
                    investor['source'] = 'OpenVC'
                    investor['scraped_date'] = pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                    self.investor_data.append(investor)
            
            logger.info(f"Scraped {len(investor_cards)} investors from OpenVC")
            
        except Exception as e:
            logger.error(f"Error scraping OpenVC: {str(e)}")
        
        time.sleep(SCRAPING_CONFIG['request_delay'])
    
    def scrape_growjo_data(self):
        """Scrape investor and company data from Growjo"""
        logger.info("Scraping Growjo investor data...")
        
        try:
            # Scrape the main Growjo page for company data
            url = INVESTOR_DATA_SOURCES['growjo']['url']
            response = self.session.get(url, timeout=SCRAPING_CONFIG['timeout'])
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find company entries that might have investor information
            company_rows = soup.find_all('tr') + soup.find_all('div', class_=['company-row', 'listing'])
            
            for row in company_rows[:50]:  # Limit to first 50 entries
                try:
                    # Extract company data
                    company_data = {}
                    
                    # Company name
                    name_elem = row.find(['td', 'span', 'div'], class_=['company-name', 'name'])
                    if name_elem:
                        company_data['company_name'] = name_elem.get_text(strip=True)
                    
                    # Revenue
                    revenue_elem = row.find(['td', 'span'], class_=['revenue', 'estimated-revenue'])
                    if revenue_elem:
                        company_data['estimated_revenue'] = revenue_elem.get_text(strip=True)
                    
                    # Employees
                    employees_elem = row.find(['td', 'span'], class_=['employees', 'employee-count'])
                    if employees_elem:
                        company_data['employees'] = employees_elem.get_text(strip=True)
                    
                    # Funding/Investors
                    investors_elem = row.find(['td', 'span'], class_=['investors', 'funding', 'backers'])
                    if investors_elem:
                        company_data['investors'] = investors_elem.get_text(strip=True)
                    
                    # Industry
                    industry_elem = row.find(['td', 'span'], class_=['industry', 'sector'])
                    if industry_elem:
                        company_data['industry'] = industry_elem.get_text(strip=True)
                    
                    if company_data.get('company_name'):
                        company_data['source'] = 'Growjo'
                        company_data['scraped_date'] = pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                        self.investor_data.append(company_data)
                
                except Exception as e:
                    continue
            
            logger.info(f"Scraped company/investor data from Growjo")
            
        except Exception as e:
            logger.error(f"Error scraping Growjo: {str(e)}")
        
        time.sleep(SCRAPING_CONFIG['request_delay'])
    
    def scrape_crunchbase_free(self):
        """Scrape free Crunchbase investor data"""
        logger.info("Scraping Crunchbase free tier data...")
        
        try:
            url = INVESTOR_DATA_SOURCES['crunchbase_free']['url']
            response = self.session.get(url, timeout=SCRAPING_CONFIG['timeout'])
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find investor profiles
            investor_elements = soup.find_all('div', class_=['entity-list-card', 'investor-card'])
            
            for elem in investor_elements:
                investor = {}
                
                # Investor name
                name_elem = elem.find(['h3', 'h4', 'a'], class_=['field-name', 'entity-name'])
                if name_elem:
                    investor['investor_name'] = name_elem.get_text(strip=True)
                
                # Location
                location_elem = elem.find(['span', 'div'], class_=['location', 'field-location'])
                if location_elem:
                    investor['location'] = location_elem.get_text(strip=True)
                
                # Investment count
                investments_elem = elem.find(['span', 'div'], class_=['investments', 'investment-count'])
                if investments_elem:
                    investor['investment_count'] = investments_elem.get_text(strip=True)
                
                if investor.get('investor_name'):
                    investor['source'] = 'Crunchbase'
                    investor['scraped_date'] = pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                    self.investor_data.append(investor)
            
            logger.info(f"Scraped {len(investor_elements)} investors from Crunchbase")
            
        except Exception as e:
            logger.error(f"Error scraping Crunchbase: {str(e)}")
        
        time.sleep(SCRAPING_CONFIG['request_delay'])
    
    def get_alpha_vantage_data(self, symbol):
        """Get company data from Alpha Vantage API"""
        api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        if not api_key:
            logger.warning("Alpha Vantage API key not found")
            return None
        
        try:
            url = f"https://www.alphavantage.co/query"
            params = {
                'function': 'OVERVIEW',
                'symbol': symbol,
                'apikey': api_key
            }
            
            response = self.session.get(url, params=params, timeout=SCRAPING_CONFIG['timeout'])
            response.raise_for_status()
            
            data = response.json()
            return data
            
        except Exception as e:
            logger.error(f"Error fetching Alpha Vantage data for {symbol}: {str(e)}")
            return None
    
    def scrape_all_sources(self):
        """Scrape all configured investor data sources"""
        logger.info("Starting investor data scraping from all sources...")
        
        # Scrape different sources
        self.scrape_openvc_investors()
        self.scrape_growjo_data()
        self.scrape_crunchbase_free()
        
        logger.info(f"Total records scraped: {len(self.investor_data)}")
        return self.investor_data
    
    def save_to_excel(self, filename="investor_data.xlsx"):
        """Save scraped data to Excel file"""
        if not self.investor_data:
            logger.warning("No data to save")
            return
        
        try:
            df = pd.DataFrame(self.investor_data)
            
            # Clean and standardize data
            df = df.fillna('')
            
            # Create Excel writer with multiple sheets
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # Main data sheet
                df.to_excel(writer, sheet_name='All_Investors', index=False)
                
                # Source-wise sheets
                for source in df['source'].unique():
                    if pd.notna(source):
                        source_df = df[df['source'] == source]
                        source_df.to_excel(writer, sheet_name=f'{source}_Data', index=False)
            
            logger.info(f"Data saved to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error saving to Excel: {str(e)}")
            return None

def main():
    """Main execution function"""
    scraper = InvestorDataScraper()
    
    # Scrape all sources
    data = scraper.scrape_all_sources()
    
    # Save to Excel
    if data:
        excel_file = scraper.save_to_excel()
        print(f"Investor data saved to: {excel_file}")
        print(f"Total records: {len(data)}")
        
        # Display sample data
        if len(data) > 0:
            print("\nSample data:")
            print(pd.DataFrame(data[:5]))
    else:
        print("No data scraped")

if __name__ == "__main__":
    main()