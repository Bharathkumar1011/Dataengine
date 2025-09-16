"""
Main Orchestrator Script
Coordinates the entire investor data scraping and feature extraction pipeline
"""

import os
import sys
import logging
import json
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

# Import our custom modules
from investor_scraper import InvestorDataScraper
from news_scraper import InvestorNewsScraper
from feature_extractor import InvestorFeatureExtractor

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('investor_pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class InvestorDataPipeline:
    def __init__(self):
        self.investor_scraper = InvestorDataScraper()
        self.news_scraper = InvestorNewsScraper()
        self.feature_extractor = InvestorFeatureExtractor()
        
        self.results = {
            'investor_data_file': None,
            'news_data_file': None,
            'features_file': None,
            'summary_file': None,
            'execution_summary': {}
        }
    
    def run_full_pipeline(self):
        """Execute the complete investor data pipeline"""
        logger.info("=" * 60)
        logger.info("STARTING INVESTOR DATA PIPELINE")
        logger.info("=" * 60)
        
        start_time = datetime.now()
        
        try:
            # Step 1: Scrape Investor Data
            logger.info("\n🔍 STEP 1: Scraping Investor Data")
            logger.info("-" * 40)
            
            investor_data = self.investor_scraper.scrape_all_sources()
            if investor_data:
                self.results['investor_data_file'] = self.investor_scraper.save_to_excel()
                logger.info(f"✅ Scraped {len(investor_data)} investor records")
            else:
                logger.warning("⚠️  No investor data scraped")
            
            # Step 2: Scrape News Data
            logger.info("\n📰 STEP 2: Scraping News Data")
            logger.info("-" * 40)
            
            news_data = self.news_scraper.scrape_all_news_sources()
            if news_data:
                self.results['news_data_file'] = self.news_scraper.save_to_excel()
                logger.info(f"✅ Scraped {len(news_data)} news articles")
            else:
                logger.warning("⚠️  No news data scraped")
            
            # Step 3: Feature Extraction
            logger.info("\n🧠 STEP 3: Extracting Features")
            logger.info("-" * 40)
            
            if investor_data:
                investor_df = pd.DataFrame(investor_data)
                news_df = pd.DataFrame(news_data) if news_data else None
                
                features = self.feature_extractor.process_investor_data(investor_df, news_df)
                
                if features:
                    self.results['features_file'] = self.feature_extractor.save_features_to_json(features)
                    
                    # Create summary
                    summary = self.feature_extractor.create_feature_summary(features)
                    self.results['summary_file'] = "feature_summary.json"
                    with open(self.results['summary_file'], 'w') as f:
                        json.dump(summary, f, indent=2)
                    
                    logger.info(f"✅ Extracted features for {len(features)} investors")
                else:
                    logger.warning("⚠️  No features extracted")
            else:
                logger.warning("⚠️  Skipping feature extraction - no investor data")
            
            # Step 4: Generate Execution Summary
            end_time = datetime.now()
            execution_time = end_time - start_time
            
            self.results['execution_summary'] = {
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'execution_time_minutes': round(execution_time.total_seconds() / 60, 2),
                'investor_records_scraped': len(investor_data) if investor_data else 0,
                'news_articles_scraped': len(news_data) if news_data else 0,
                'features_extracted': len(features) if 'features' in locals() and features else 0,
                'files_generated': [f for f in self.results.values() if f and isinstance(f, str)],
                'success': True
            }
            
            # Save execution summary
            with open('execution_summary.json', 'w') as f:
                json.dump(self.results, f, indent=2)
            
            logger.info("\n" + "=" * 60)
            logger.info("✅ PIPELINE COMPLETED SUCCESSFULLY")
            logger.info("=" * 60)
            
            return self.results
            
        except Exception as e:
            logger.error(f"❌ Pipeline failed: {str(e)}")
            self.results['execution_summary']['success'] = False
            self.results['execution_summary']['error'] = str(e)
            return self.results
    
    def print_summary(self):
        """Print a detailed summary of the pipeline execution"""
        summary = self.results.get('execution_summary', {})
        
        print("\n" + "=" * 70)
        print("📊 INVESTOR DATA PIPELINE SUMMARY")
        print("=" * 70)
        
        print(f"⏱️  Execution Time: {summary.get('execution_time_minutes', 0)} minutes")
        print(f"📈 Investor Records: {summary.get('investor_records_scraped', 0)}")
        print(f"📰 News Articles: {summary.get('news_articles_scraped', 0)}")
        print(f"🎯 Features Extracted: {summary.get('features_extracted', 0)}")
        print(f"📁 Files Generated: {len(summary.get('files_generated', []))}")
        
        if summary.get('success'):
            print("✅ Status: SUCCESS")
        else:
            print("❌ Status: FAILED")
            if 'error' in summary:
                print(f"❌ Error: {summary['error']}")
        
        print("\n📁 Generated Files:")
        for file_type, filename in self.results.items():
            if filename and isinstance(filename, str) and filename.endswith(('.xlsx', '.json')):
                if os.path.exists(filename):
                    size = os.path.getsize(filename)
                    print(f"   • {file_type}: {filename} ({size:,} bytes)")
                else:
                    print(f"   • {file_type}: {filename} (not found)")
        
        print("\n🎯 Feature Coverage:")
        try:
            with open('feature_summary.json', 'r') as f:
                feature_summary = json.load(f)
            
            for feature, data in feature_summary.get('feature_coverage', {}).items():
                percentage = data.get('percentage', 0)
                count = data.get('count', 0)
                print(f"   • {feature.replace('_', ' ').title()}: {percentage}% ({count} records)")
                
        except FileNotFoundError:
            print("   • Feature summary not available")
        
        print("=" * 70)

def setup_directories():
    """Create necessary directories for output files"""
    directories = ['data', 'logs', 'outputs']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

def check_requirements():
    """Check if all required packages are installed"""
    required_packages = [
        'requests', 'beautifulsoup4', 'pandas', 'openpyxl', 
        'feedparser', 'python-dotenv', 'nltk', 'scikit-learn'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing required packages: {missing_packages}")
        logger.error("Please install them using: pip install -r requirements.txt")
        return False
    
    return True

def main():
    """Main execution function"""
    print("🚀 Investor Data Scraping & Feature Extraction Pipeline")
    print("=" * 60)
    
    # Setup
    setup_directories()
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check environment variables
    required_env_vars = ['USER_AGENT']
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    if missing_vars:
        logger.warning(f"Missing environment variables: {missing_vars}")
        logger.warning("Some features may not work optimally")
    
    # Initialize and run pipeline
    pipeline = InvestorDataPipeline()
    
    try:
        results = pipeline.run_full_pipeline()
        pipeline.print_summary()
        
        # Final instructions
        print("\n📋 NEXT STEPS:")
        print("1. Review the generated Excel files for scraped data")
        print("2. Check extracted_features.json for structured features")
        print("3. Use feature_summary.json for analysis insights")
        print("4. Check investor_pipeline.log for detailed logs")
        
        return results
        
    except KeyboardInterrupt:
        logger.info("Pipeline interrupted by user")
        return None
    except Exception as e:
        logger.error(f"Pipeline failed with error: {str(e)}")
        return None

if __name__ == "__main__":
    results = main()