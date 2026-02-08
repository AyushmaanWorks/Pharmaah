import json
import argparse
import os
import enum
from typing import List, Dict, Any, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# NEW SDK IMPORT
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from tqdm import tqdm

# --- SCHEMA DEFINITIONS ---
class ToneEnum(str, enum.Enum):
    TECHNICAL = "technical"
    REGULATORY = "regulatory"
    PROMOTIONAL = "promotional"
    CAUTIONARY = "cautionary"
    NEUTRAL = "neutral"
    URGENT = "urgent"

class ArticleAnalysis(BaseModel):
    tone: ToneEnum
    sentiment: str
    sentiment_score: float
    credibility_score: float
    information_density: float
    target_audience: List[str]
    key_signals: List[str]
    importance_weight: float
    reasoning: str

# --- CORE LOGIC ---
def analyze_article_linguistic(article: Dict[str, Any], client, model_id: str) -> Dict[str, Any]:
    article_text = f"Title: {article.get('title')}\nContent: {article.get('content_text', '')[:5000]}"
    
    try:
        # NEW SDK CALL
        response = client.models.generate_content(
            model=model_id,
            contents=article_text,
            config=types.GenerateContentConfig(
                system_instruction="You are an expert pharma linguistic analyst. Provide structured JSON analysis.",
                response_mime_type="application/json",
                response_schema=ArticleAnalysis,
                temperature=0.1
            )
        )
        # response.parsed contains the validated Pydantic object automatically
        analysis = response.parsed
        
        return {
            "url": article.get("url"),
            "linguistic_analysis": analysis.model_dump(),
            "analyzed_at": datetime.now().isoformat()
        }
    except Exception as e:
        return {"url": article.get("url"), "linguistic_analysis": {"error": str(e), "importance_weight": 0.5}}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="linguistic_analyzed.json")
    parser.add_argument("--stats", default="linguistic_stats.json") # FIXED: Added this
    parser.add_argument("--workers", type=int, default=5)          # FIXED: Added this
    parser.add_argument("--model", default="gemini-2.5-flash-lite")
    parser.add_argument("--api-key")
    args = parser.parse_args()

    api_key = args.api_key or os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    with open(args.input, 'r', encoding='utf-8') as f:
        articles = json.load(f)

    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(analyze_article_linguistic, a, client, args.model) for a in articles]
        for f in tqdm(as_completed(futures), total=len(articles)):
            results.append(f.result())

    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"Done. Saved results to {args.output} and stats to {args.stats}")

if __name__ == "__main__":
    main()