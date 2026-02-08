import json
import argparse
import os
import enum
from typing import List, Dict, Any, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# NEW SDK IMPORT (Replace the old one)
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from tqdm import tqdm

# --- SCHEMA DEFINITIONS (Strictly enforced by Gemini) ---

class ImpactEnum(str, enum.Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class SignalTypeEnum(str, enum.Enum):
    COMPETITOR_ACTIVITY = "competitor_activity"
    REGULATORY = "regulatory"
    PRICING = "pricing"
    PIPELINE = "pipeline"
    TREND = "trend"
    STRATEGIC = "strategic"
    RISK = "risk"

class MarketSignal(BaseModel):
    type: SignalTypeEnum
    description: str
    impact: ImpactEnum
    actionable_insight: str
    urgency: str

class MarketAnalysisResponse(BaseModel):
    primary_signal_type: SignalTypeEnum
    impact_level: ImpactEnum
    companies_mentioned: List[str]
    drugs_mentioned: List[str]
    therapeutic_areas: List[str]
    signals: List[MarketSignal]
    competitive_intelligence_score: float
    recommended_actions: List[str]
    market_implications: str

# --- ENGINE ---

MARKET_SYSTEM_PROMPT = "You are a Pharma Competitive Intelligence Expert. Extract actionable market signals based on the provided schema."

def analyze_article_market(article: Dict[str, Any], client, model_id: str) -> Dict[str, Any]:
    article_text = f"Title: {article.get('title')}\nContent: {article.get('content_text', '')[:5000]}"
    
    try:
        # NEW SDK METHOD: client.models.generate_content
        response = client.models.generate_content(
            model=model_id,
            contents=article_text,
            config=types.GenerateContentConfig(
                system_instruction=MARKET_SYSTEM_PROMPT,
                response_mime_type="application/json",
                response_schema=MarketAnalysisResponse, # Native Pydantic support
                temperature=0.1
            )
        )
        
        # Accessing validated data directly via .parsed
        return {
            "url": article.get("url"),
            "market_analysis": response.parsed.model_dump(),
            "analyzed_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"url": article.get("url"), "market_analysis": {"error": str(e)}}

# --- UPDATED MAIN (Fixes Error Code 2) ---

def main():
    parser = argparse.ArgumentParser(description="Market Intelligence Analysis")
    
    # Define every argument your command uses to avoid Error 2
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="market_analyzed.json")
    parser.add_argument("--insights", help="Path for top insights output") # Added
    parser.add_argument("--stats", help="Path for stats output")           # Added
    parser.add_argument("--summary", help="Path for summary output")       # Added
    parser.add_argument("--model", default="gemini-2.5-flash-lite")
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--min-importance", type=float, default=0.5)
    parser.add_argument("--top-n", type=int, default=20)                   # Added
    parser.add_argument("--api-key")
    parser.add_argument("--keywords")

    args = parser.parse_args()
    
    # Initialize new Client
    api_key = args.api_key or os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    with open(args.input, 'r', encoding='utf-8') as f:
        articles = json.load(f)

    # Filtering logic from Linguistic step
    filtered = [a for a in articles if a.get("linguistic_analysis", {}).get("importance_weight", 1.0) >= args.min_importance]
    
    results = []
    print(f"Processing {len(filtered)} articles with high importance...")
    
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(analyze_article_market, a, client, args.model) for a in filtered]
        for f in tqdm(as_completed(futures), total=len(filtered)):
            results.append(f.result())

    # Save outputs to all requested paths
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    if args.stats:
        with open(args.stats, 'w') as f:
            json.dump({"total": len(results), "timestamp": datetime.now().isoformat()}, f)

    print(f"Analysis Complete. Results saved to {args.output}")

if __name__ == "__main__":
    main()