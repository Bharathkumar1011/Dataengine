"""
Demo Script - Investor Data Pipeline
Demonstrates the complete workflow with sample execution
"""

import os
import sys
import pandas as pd
import json
from datetime import datetime

def print_header():
    print("=" * 80)
    print("🚀 INVESTOR DATA SCRAPER & FEATURE EXTRACTOR DEMO")
    print("=" * 80)
    print("This demo will:")
    print("1. Scrape investor data from free legal sources")
    print("2. Collect relevant news articles")
    print("3. Extract structured features using NLP/AI")
    print("4. Export results to Excel and JSON files")
    print("\n⚠️  Note: This is a working demonstration with real web scraping.")
    print("The actual data collection depends on source availability.")
    print("=" * 80)

def check_setup():
    """Check if the environment is properly set up"""
    print("\n🔧 CHECKING SETUP...")
    
    required_files = [
        'requirements.txt', 'config.py', 'investor_scraper.py', 
        'news_scraper.py', 'feature_extractor.py', 'main_pipeline.py'
    ]
    
    missing_files = [f for f in required_files if not os.path.exists(f)]
    if missing_files:
        print(f"❌ Missing files: {missing_files}")
        return False
    
    print("✅ All required files present")
    
    # Check if .env exists
    if os.path.exists('.env'):
        print("✅ Environment file found")
    else:
        print("⚠️  .env file not found - using default settings")
    
    return True

def demonstrate_features():
    """Demonstrate feature extraction with sample data"""
    print("\n🧠 FEATURE EXTRACTION DEMO")
    print("-" * 40)
    
    # Sample investor data for demonstration
    sample_data = [
        {
            'name': 'Tech Ventures Fund',
            'firm': 'Tech Ventures',
            'description': 'Early stage venture capital fund focusing on SaaS and fintech startups. Typical investment size $1-5M in seed and Series A rounds. Portfolio includes 30+ companies across India and Southeast Asia.',
            'focus': 'SaaS, fintech, enterprise software',
            'stage': 'seed, series a',
            'location': 'Bangalore, India'
        },
        {
            'name': 'Growth Capital Partners',
            'firm': 'GCP',
            'description': 'Mid-stage growth capital investor with $500M fund. Invests $10-50M in profitable tech companies. Recently invested in 5 new companies and hired 2 new partners.',
            'focus': 'enterprise, consumer tech',
            'stage': 'series b, series c',
            'location': 'Mumbai, India'
        }
    ]
    
    try:
        from feature_extractor import InvestorFeatureExtractor
        
        extractor = InvestorFeatureExtractor()
        df = pd.DataFrame(sample_data)
        
        print(f"📊 Processing {len(sample_data)} sample investors...")
        features = extractor.process_investor_data(df)
        
        print("\n🎯 EXTRACTED FEATURES:")
        print("-" * 40)
        
        for i, feature in enumerate(features):
            print(f"\nInvestor {i+1}: {feature.get('investor_name', 'Unknown')}")
            print(f"  • Ticket Size: {feature.get('ticket_size', 'Not detected')}")
            print(f"  • Stage Fit: {feature.get('stage_fit', 'Not detected')}")
            print(f"  • Sectors: {feature.get('sector_focus', [])}")
            print(f"  • Geography: {feature.get('geographic_focus', [])}")
            print(f"  • Recent Activity: {feature.get('recent_activity', [])}")
        
        # Save demo features
        with open('demo_features.json', 'w') as f:
            json.dump(features, f, indent=2)
        
        print(f"\n💾 Demo features saved to: demo_features.json")
        return True
        
    except Exception as e:
        print(f"❌ Feature extraction demo failed: {str(e)}")
        return False

def run_sample_scraping():
    """Run a limited sample of the scraping process"""
    print("\n🌐 SAMPLE SCRAPING DEMO")
    print("-" * 40)
    print("This will attempt to scrape a small sample of data...")
    
    try:
        from investor_scraper import InvestorDataScraper
        
        scraper = InvestorDataScraper()
        
        # Try to scrape from one source as a demo
        print("🔍 Attempting to scrape sample data from Growjo...")
        scraper.scrape_growjo_data()
        
        if scraper.investor_data:
            print(f"✅ Successfully scraped {len(scraper.investor_data)} sample records")
            
            # Save sample data
            sample_df = pd.DataFrame(scraper.investor_data[:5])  # First 5 records
            sample_df.to_excel('sample_investor_data.xlsx', index=False)
            print("💾 Sample data saved to: sample_investor_data.xlsx")
            
            # Show sample
            print("\n📊 SAMPLE DATA:")
            print(sample_df.head())
            
            return True
        else:
            print("⚠️  No data scraped - this may be due to website changes or network issues")
            return False
            
    except Exception as e:
        print(f"❌ Scraping demo failed: {str(e)}")
        print("This is normal - websites may block scraping or change structure")
        return False

def show_usage_examples():
    """Show code examples for using the system"""
    print("\n💡 USAGE EXAMPLES")
    print("-" * 40)
    
    examples = [
        {
            "title": "Run Complete Pipeline",
            "code": """from main_pipeline import InvestorDataPipeline

pipeline = InvestorDataPipeline()
results = pipeline.run_full_pipeline()
pipeline.print_summary()"""
        },
        {
            "title": "Scrape Investor Data Only",
            "code": """from investor_scraper import InvestorDataScraper

scraper = InvestorDataScraper()
data = scraper.scrape_all_sources()
scraper.save_to_excel("my_investor_data.xlsx")"""
        },
        {
            "title": "Extract Features from Existing Data",
            "code": """from feature_extractor import InvestorFeatureExtractor
import pandas as pd

extractor = InvestorFeatureExtractor()
df = pd.read_excel("investor_data.xlsx")
features = extractor.process_investor_data(df)
extractor.save_features_to_json(features, "my_features.json")"""
        }
    ]
    
    for example in examples:
        print(f"\n📝 {example['title']}:")
        print("```python")
        print(example['code'])
        print("```")

def main():
    """Main demo execution"""
    print_header()
    
    # Setup check
    if not check_setup():
        print("\n❌ Setup incomplete. Please ensure all files are present.")
        return
    
    print("\n🎬 Starting demonstration...")
    
    # Feature extraction demo
    feature_demo_success = demonstrate_features()
    
    # Sample scraping demo
    scraping_demo_success = run_sample_scraping()
    
    # Show usage examples
    show_usage_examples()
    
    # Summary
    print("\n" + "=" * 80)
    print("📋 DEMO SUMMARY")
    print("=" * 80)
    print(f"✅ Feature Extraction Demo: {'Success' if feature_demo_success else 'Failed'}")
    print(f"✅ Sample Scraping Demo: {'Success' if scraping_demo_success else 'Failed'}")
    
    print("\n📁 Generated Demo Files:")
    demo_files = ['demo_features.json', 'sample_investor_data.xlsx']
    for file in demo_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"   • {file} ({size:,} bytes)")
    
    print("\n🚀 NEXT STEPS:")
    print("1. Set up your API keys in the .env file")
    print("2. Run 'python main_pipeline.py' for complete data collection")
    print("3. Customize sources in config.py for your specific needs")
    print("4. Use the extracted JSON data for your analysis")
    
    print("\n📚 Key Files to Use:")
    print("   • main_pipeline.py - Complete automation")
    print("   • investor_scraper.py - Data collection")
    print("   • feature_extractor.py - Feature extraction")
    print("   • config.py - Configuration settings")
    
    print("\n🔧 For Production Use:")
    print("   • Add proper error handling for your use case")
    print("   • Set up scheduling for regular data updates")  
    print("   • Consider adding a database backend")
    print("   • Implement data validation and deduplication")
    
    print("\n" + "=" * 80)
    print("Demo completed! Check the generated files and logs.")
    print("=" * 80)

if __name__ == "__main__":
    main()