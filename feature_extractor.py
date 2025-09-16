"""
Feature Extraction Engine for Investor Data
Extracts structured features from raw investor and news data using NLP and AI
"""

import pandas as pd
import numpy as np
import json
import re
import logging
from datetime import datetime
from typing import Dict, List, Any
import os
from dotenv import load_dotenv

# NLP Libraries
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from textblob import TextBlob

# AI/LLM Integration
try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    logging.warning("Groq not available. Using rule-based extraction only.")

from config import INVESTOR_FEATURES

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class InvestorFeatureExtractor:
    def __init__(self):
        self.groq_client = None
        if GROQ_AVAILABLE and os.getenv('GROQ_API_KEY'):
            self.groq_client = Groq(api_key=os.getenv('GROQ_API_KEY'))
        
        # Download required NLTK data
        self._setup_nltk()
        
        # Initialize feature extractors
        self.tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')
        
    def _setup_nltk(self):
        """Download required NLTK data"""
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')
        
        try:
            nltk.data.find('corpora/stopwords')
        except LookupError:
            nltk.download('stopwords')
    
    def extract_ticket_size(self, text: str) -> Dict:
        """Extract investment ticket size information"""
        if not text:
            return {"ticket_size": None, "confidence": 0}
        
        text = str(text).lower()
        
        # Patterns for investment amounts
        amount_patterns = [
            r'\$(\d+(?:\.\d+)?)\s*(?:million|m|mn)',
            r'\$(\d+(?:\.\d+)?)\s*(?:billion|b|bn)',
            r'\$(\d+(?:\.\d+)?)\s*(?:thousand|k)',
            r'(\d+(?:\.\d+)?)\s*(?:million|m|mn)\s*(?:dollar|usd|\$)',
            r'(\d+(?:\.\d+)?)\s*(?:billion|b|bn)\s*(?:dollar|usd|\$)',
            r'ticket.*?(\d+(?:\.\d+)?)\s*(?:million|m|mn)',
            r'investment.*?(\d+(?:\.\d+)?)\s*(?:million|m|mn)'
        ]
        
        amounts = []
        for pattern in amount_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                try:
                    amount = float(match)
                    if 'billion' in pattern or 'b' in pattern:
                        amount *= 1000  # Convert to millions
                    elif 'thousand' in pattern or 'k' in pattern:
                        amount /= 1000  # Convert to millions
                    amounts.append(amount)
                except ValueError:
                    continue
        
        if amounts:
            avg_amount = np.mean(amounts)
            if avg_amount < 1:
                category = "Micro ($0.1-1M)"
            elif avg_amount < 10:
                category = "Small ($1-10M)"
            elif avg_amount < 50:
                category = "Mid ($10-50M)"
            else:
                category = "Large ($50M+)"
            
            return {
                "ticket_size": category,
                "average_amount_millions": round(avg_amount, 2),
                "confidence": min(len(amounts) * 0.3, 1.0)
            }
        
        return {"ticket_size": None, "confidence": 0}
    
    def extract_stage_fit(self, text: str) -> Dict:
        """Extract investment stage preferences"""
        if not text:
            return {"stage_fit": None, "confidence": 0}
        
        text = str(text).lower()
        
        stage_keywords = {
            "early": ["seed", "pre-seed", "angel", "early stage", "series a", "startup"],
            "mid": ["series b", "series c", "growth", "expansion", "scale", "mid-stage"],
            "late": ["series d", "series e", "late stage", "pre-ipo", "mature", "established"]
        }
        
        stage_scores = {}
        for stage, keywords in stage_keywords.items():
            score = sum(text.count(keyword) for keyword in keywords)
            stage_scores[stage] = score
        
        if any(stage_scores.values()):
            primary_stage = max(stage_scores, key=stage_scores.get)
            confidence = stage_scores[primary_stage] / sum(stage_scores.values())
            
            return {
                "stage_fit": primary_stage,
                "stage_scores": stage_scores,
                "confidence": confidence
            }
        
        return {"stage_fit": None, "confidence": 0}
    
    def extract_sector_focus(self, text: str) -> Dict:
        """Extract sector/industry focus"""
        if not text:
            return {"sector_focus": [], "confidence": 0}
        
        text = str(text).lower()
        
        sector_keywords = {
            "fintech": ["fintech", "financial technology", "payments", "banking", "lending"],
            "healthtech": ["healthtech", "healthcare", "medical", "biotech", "pharma"],
            "edtech": ["edtech", "education", "learning", "training"],
            "enterprise": ["enterprise", "b2b", "saas", "software"],
            "consumer": ["consumer", "b2c", "retail", "e-commerce", "marketplace"],
            "deep_tech": ["ai", "machine learning", "blockchain", "iot", "quantum"],
            "mobility": ["mobility", "transportation", "automotive", "logistics"],
            "climate": ["climate", "green", "renewable", "sustainability", "clean energy"]
        }
        
        sector_scores = {}
        for sector, keywords in sector_keywords.items():
            score = sum(text.count(keyword) for keyword in keywords)
            sector_scores[sector] = score
        
        identified_sectors = [sector for sector, score in sector_scores.items() if score > 0]
        total_score = sum(sector_scores.values())
        
        return {
            "sector_focus": identified_sectors,
            "sector_scores": sector_scores,
            "confidence": min(total_score * 0.1, 1.0) if total_score > 0 else 0
        }
    
    def extract_geographic_focus(self, text: str) -> Dict:
        """Extract geographic investment focus"""
        if not text:
            return {"geographic_focus": [], "confidence": 0}
        
        text = str(text).lower()
        
        geo_keywords = {
            "india": ["india", "indian", "mumbai", "bangalore", "delhi", "hyderabad", "chennai"],
            "us": ["united states", "america", "silicon valley", "new york", "san francisco"],
            "europe": ["europe", "european", "london", "berlin", "paris", "amsterdam"],
            "southeast_asia": ["singapore", "thailand", "malaysia", "indonesia", "vietnam"],
            "china": ["china", "chinese", "beijing", "shanghai", "hong kong"],
            "global": ["global", "international", "worldwide", "multi-geography"]
        }
        
        geo_scores = {}
        for region, keywords in geo_keywords.items():
            score = sum(text.count(keyword) for keyword in keywords)
            geo_scores[region] = score
        
        identified_regions = [region for region, score in geo_scores.items() if score > 0]
        total_score = sum(geo_scores.values())
        
        return {
            "geographic_focus": identified_regions,
            "geo_scores": geo_scores,
            "confidence": min(total_score * 0.1, 1.0) if total_score > 0 else 0
        }
    
    def extract_recent_activity(self, text: str) -> Dict:
        """Extract recent activity signals"""
        if not text:
            return {"recent_activity": [], "confidence": 0}
        
        text = str(text).lower()
        
        activity_keywords = {
            "fundraising": ["raised fund", "new fund", "fundraising", "capital raise"],
            "hiring": ["hiring", "team expansion", "new partner", "joins"],
            "new_deals": ["invested in", "led round", "participated", "backed"],
            "awards": ["award", "recognition", "named", "listed", "ranked"],
            "thought_leadership": ["published", "spoke at", "keynote", "interview", "quoted"]
        }
        
        activities = []
        activity_scores = {}
        
        for activity, keywords in activity_keywords.items():
            score = sum(text.count(keyword) for keyword in keywords)
            activity_scores[activity] = score
            if score > 0:
                activities.append(activity)
        
        total_score = sum(activity_scores.values())
        
        return {
            "recent_activity": activities,
            "activity_scores": activity_scores,
            "confidence": min(total_score * 0.15, 1.0) if total_score > 0 else 0
        }
    
    def extract_with_ai(self, text: str, feature_type: str) -> Dict:
        """Use AI (Groq) for advanced feature extraction"""
        if not self.groq_client or not text:
            return {"error": "AI extraction not available"}
        
        prompts = {
            "ticket_size": f"Extract investment ticket size information from this text. Return ticket size range (e.g., '$1M-10M'): {text[:1000]}",
            "stage_fit": f"Identify investment stage preferences (early/mid/late) from this text: {text[:1000]}",
            "sector_focus": f"Extract sector/industry focus areas from this investor text: {text[:1000]}",
            "value_add": f"Identify value-add services this investor provides beyond capital: {text[:1000]}"
        }
        
        try:
            response = self.groq_client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompts.get(feature_type, f"Analyze this investor text for {feature_type}: {text[:1000]}")
                    }
                ],
                model="mixtral-8x7b-32768",
                temperature=0.1,
                max_tokens=200
            )
            
            return {
                "ai_extraction": response.choices[0].message.content,
                "confidence": 0.8
            }
            
        except Exception as e:
            logger.error(f"AI extraction error: {str(e)}")
            return {"error": str(e)}
    
    def process_investor_data(self, investor_df: pd.DataFrame, news_df: pd.DataFrame = None) -> List[Dict]:
        """Process all investor data and extract features"""
        logger.info("Starting feature extraction from investor data...")
        
        results = []
        
        for idx, row in investor_df.iterrows():
            try:
                # Combine all text data for analysis
                text_data = ""
                for col in ['name', 'firm', 'focus', 'description', 'website', 'content']:
                    if col in row and pd.notna(row[col]):
                        text_data += str(row[col]) + " "
                
                # Add relevant news data if available
                if news_df is not None and 'name' in row:
                    investor_name = str(row['name']).lower()
                    relevant_news = news_df[
                        news_df['content'].str.contains(investor_name, case=False, na=False) |
                        news_df['title'].str.contains(investor_name, case=False, na=False)
                    ]
                    for _, news_row in relevant_news.iterrows():
                        text_data += str(news_row.get('content', '')) + " " + str(news_row.get('title', '')) + " "
                
                # Extract features
                features = {
                    "investor_id": idx,
                    "investor_name": row.get('name', ''),
                    "firm_name": row.get('firm', ''),
                    "source": row.get('source', ''),
                    "extraction_date": datetime.now().isoformat()
                }
                
                # Extract each feature
                features.update(self.extract_ticket_size(text_data))
                features.update(self.extract_stage_fit(text_data))
                features.update(self.extract_sector_focus(text_data))
                features.update(self.extract_geographic_focus(text_data))
                features.update(self.extract_recent_activity(text_data))
                
                # AI-powered extraction if available
                if self.groq_client:
                    ai_features = {}
                    for feature in ["ticket_size", "stage_fit", "sector_focus", "value_add"]:
                        ai_result = self.extract_with_ai(text_data, feature)
                        if "ai_extraction" in ai_result:
                            ai_features[f"{feature}_ai"] = ai_result["ai_extraction"]
                    features.update(ai_features)
                
                results.append(features)
                
                if idx % 10 == 0:
                    logger.info(f"Processed {idx + 1} investors...")
                
            except Exception as e:
                logger.error(f"Error processing investor {idx}: {str(e)}")
                continue
        
        logger.info(f"Completed feature extraction for {len(results)} investors")
        return results
    
    def save_features_to_json(self, features: List[Dict], filename: str = "extracted_features.json"):
        """Save extracted features to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(features, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Features saved to {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"Error saving features to JSON: {str(e)}")
            return None
    
    def create_feature_summary(self, features: List[Dict]) -> Dict:
        """Create summary statistics of extracted features"""
        if not features:
            return {}
        
        summary = {
            "total_investors": len(features),
            "extraction_date": datetime.now().isoformat(),
            "feature_coverage": {}
        }
        
        # Calculate coverage for each feature
        feature_fields = ['ticket_size', 'stage_fit', 'sector_focus', 'geographic_focus', 'recent_activity']
        
        for field in feature_fields:
            non_null_count = sum(1 for f in features if f.get(field) and f.get(field) != [])
            coverage = non_null_count / len(features) if features else 0
            summary["feature_coverage"][field] = {
                "count": non_null_count,
                "percentage": round(coverage * 100, 2)
            }
        
        # Stage distribution
        stages = [f.get('stage_fit') for f in features if f.get('stage_fit')]
        summary["stage_distribution"] = {stage: stages.count(stage) for stage in set(stages)}
        
        # Sector distribution
        all_sectors = []
        for f in features:
            if f.get('sector_focus'):
                all_sectors.extend(f['sector_focus'])
        summary["sector_distribution"] = {sector: all_sectors.count(sector) for sector in set(all_sectors)}
        
        return summary

def main():
    """Main execution function"""
    extractor = InvestorFeatureExtractor()
    
    # Load scraped data
    try:
        investor_df = pd.read_excel("investor_data.xlsx", sheet_name="All_Investors")
        print(f"Loaded {len(investor_df)} investor records")
        
        # Try to load news data
        news_df = None
        try:
            news_df = pd.read_excel("investor_news.xlsx", sheet_name="All_News")
            print(f"Loaded {len(news_df)} news records")
        except FileNotFoundError:
            print("News data not found, proceeding with investor data only")
        
        # Extract features
        features = extractor.process_investor_data(investor_df, news_df)
        
        # Save results
        json_file = extractor.save_features_to_json(features)
        print(f"Features saved to: {json_file}")
        
        # Create and display summary
        summary = extractor.create_feature_summary(features)
        print("\nFeature Extraction Summary:")
        print(json.dumps(summary, indent=2))
        
        # Save summary
        with open("feature_summary.json", 'w') as f:
            json.dump(summary, f, indent=2)
        
    except FileNotFoundError:
        print("Error: Please run investor_scraper.py first to generate investor_data.xlsx")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()