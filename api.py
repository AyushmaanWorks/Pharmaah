"""
FastAPI Backend for Pharma Intelligence Dashboard
Serves insights, statistics, and raw data via REST API
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import json
from pathlib import Path
import glob

app = FastAPI(
    title="Pharma Intelligence API",
    description="API for pharmaceutical competitive intelligence insights",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data directory
DATA_DIR = Path("pharma_intel_output")

# Response Models
class Insight(BaseModel):
    title: str
    url: str
    published: Optional[str]
    source: str
    relevance_score: float
    impact_level: str
    primary_signal: str
    companies: List[str]
    drugs: List[str]
    therapeutic_areas: List[str]
    market_implications: str
    recommended_actions: List[str]

class Statistics(BaseModel):
    total_articles: int
    critical_signals: int
    high_impact: int
    avg_ci_score: float
    signal_distribution: Dict[str, int]
    impact_distribution: Dict[str, int]
    top_companies: List[Dict[str, Any]]
    top_drugs: List[Dict[str, Any]]
    top_therapeutic_areas: List[Dict[str, Any]]

class PipelineRun(BaseModel):
    timestamp: str
    run_date: str
    total_articles: int
    insights_count: int

# Helper functions
def get_latest_run_dir() -> Path:
    """Get the most recent pipeline run directory"""
    run_dirs = sorted(DATA_DIR.glob("*/"), reverse=True)
    if not run_dirs:
        raise HTTPException(status_code=404, detail="No pipeline runs found")
    return run_dirs[0]

def load_json_file(filepath: Path) -> Any:
    """Load JSON file safely"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"File not found: {filepath.name}")
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail=f"Invalid JSON in {filepath.name}")

# API Endpoints

@app.get("/")
def read_root():
    """API health check"""
    return {
        "status": "healthy",
        "api": "Pharma Intelligence API",
        "version": "1.0.0",
        "endpoints": [
            "/runs",
            "/insights",
            "/statistics",
            "/summary",
            "/articles",
            "/download/{filename}"
        ]
    }

@app.get("/runs", response_model=List[PipelineRun])
def get_pipeline_runs():
    """Get list of all pipeline runs"""
    runs = []
    for run_dir in sorted(DATA_DIR.glob("*/"), reverse=True):
        try:
            config_file = run_dir / "pipeline_config.json"
            insights_file = run_dir / "5_top_insights.json"
            
            if config_file.exists() and insights_file.exists():
                config = load_json_file(config_file)
                insights = load_json_file(insights_file)
                
                runs.append({
                    "timestamp": run_dir.name,
                    "run_date": config.get("pipeline_run_date", "Unknown"),
                    "total_articles": config.get("parameters", {}).get("max_items", 0) * 10,  # estimate
                    "insights_count": len(insights)
                })
        except:
            continue
    
    return runs

@app.get("/insights", response_model=List[Insight])
def get_insights(
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)"),
    impact: Optional[str] = Query(None, description="Filter by impact level: critical, high, medium, low"),
    signal_type: Optional[str] = Query(None, description="Filter by signal type"),
    company: Optional[str] = Query(None, description="Filter by company name"),
    limit: int = Query(20, ge=1, le=100, description="Number of insights to return")
):
    """Get top insights with optional filters"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
        if not run_dir.exists():
            raise HTTPException(status_code=404, detail=f"Run {run} not found")
    else:
        run_dir = get_latest_run_dir()
    
    # Load insights
    insights_file = run_dir / "5_top_insights.json"
    insights = load_json_file(insights_file)
    
    # Apply filters
    filtered = insights
    
    if impact:
        filtered = [i for i in filtered if i.get("impact_level", "").lower() == impact.lower()]
    
    if signal_type:
        filtered = [i for i in filtered if i.get("primary_signal", "").lower() == signal_type.lower()]
    
    if company:
        filtered = [
            i for i in filtered 
            if any(company.lower() in c.lower() for c in i.get("companies", []))
        ]
    
    return filtered[:limit]

@app.get("/statistics", response_model=Statistics)
def get_statistics(
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)")
):
    """Get market statistics"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
        if not run_dir.exists():
            raise HTTPException(status_code=404, detail=f"Run {run} not found")
    else:
        run_dir = get_latest_run_dir()
    
    # Load statistics
    market_stats_file = run_dir / "4_market_stats.json"
    filter_stats_file = run_dir / "2_filter_stats.json"
    
    market_stats = load_json_file(market_stats_file)
    filter_stats = load_json_file(filter_stats_file)
    
    return {
        "total_articles": filter_stats.get("final_count", 0),
        "critical_signals": market_stats.get("critical_signals_count", 0),
        "high_impact": market_stats.get("high_impact_count", 0),
        "avg_ci_score": round(market_stats.get("avg_ci_score", 0), 2),
        "signal_distribution": market_stats.get("signal_type_distribution", {}),
        "impact_distribution": market_stats.get("impact_distribution", {}),
        "top_companies": market_stats.get("top_companies", [])[:15],
        "top_drugs": market_stats.get("top_drugs", [])[:15],
        "top_therapeutic_areas": market_stats.get("top_therapeutic_areas", [])[:10]
    }

@app.get("/summary")
def get_executive_summary(
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)")
):
    """Get executive summary"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
        if not run_dir.exists():
            raise HTTPException(status_code=404, detail=f"Run {run} not found")
    else:
        run_dir = get_latest_run_dir()
    
    # Load summary
    summary_file = run_dir / "5_executive_summary.txt"
    
    try:
        with open(summary_file, 'r', encoding='utf-8') as f:
            summary = f.read()
        return {"summary": summary}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Executive summary not found")

@app.get("/articles")
def get_articles(
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)"),
    limit: int = Query(50, ge=1, le=500, description="Number of articles to return"),
    min_quality: float = Query(0.0, ge=0.0, le=1.0, description="Minimum quality score")
):
    """Get filtered articles with analysis"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
        if not run_dir.exists():
            raise HTTPException(status_code=404, detail=f"Run {run} not found")
    else:
        run_dir = get_latest_run_dir()
    
    # Load articles
    articles_file = run_dir / "4_market_analyzed.json"
    articles = load_json_file(articles_file)
    
    # Filter by quality
    filtered = [
        a for a in articles 
        if a.get("quality_score", 0) >= min_quality
    ]
    
    return filtered[:limit]

@app.get("/search")
def search_insights(
    query: str = Query(..., description="Search query"),
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)"),
    limit: int = Query(10, ge=1, le=50)
):
    """Search insights by keyword"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
        if not run_dir.exists():
            raise HTTPException(status_code=404, detail=f"Run {run} not found")
    else:
        run_dir = get_latest_run_dir()
    
    # Load insights
    insights_file = run_dir / "5_top_insights.json"
    insights = load_json_file(insights_file)
    
    # Search
    query_lower = query.lower()
    results = []
    
    for insight in insights:
        # Search in title, companies, drugs, market implications
        searchable = " ".join([
            insight.get("title", ""),
            " ".join(insight.get("companies", [])),
            " ".join(insight.get("drugs", [])),
            insight.get("market_implications", "")
        ]).lower()
        
        if query_lower in searchable:
            results.append(insight)
    
    return results[:limit]

@app.get("/download/{filename}")
def download_file(
    filename: str,
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)")
):
    """Download a specific file from a pipeline run"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
        if not run_dir.exists():
            raise HTTPException(status_code=404, detail=f"Run {run} not found")
    else:
        run_dir = get_latest_run_dir()
    
    # Security: only allow specific files
    allowed_files = [
        "1_scraped_raw.json",
        "2_filtered.json",
        "3_linguistic_analyzed.json",
        "4_market_analyzed.json",
        "5_top_insights.json",
        "5_executive_summary.txt",
        "2_filter_stats.json",
        "3_linguistic_stats.json",
        "4_market_stats.json",
        "pipeline_config.json"
    ]
    
    if filename not in allowed_files:
        raise HTTPException(status_code=403, detail="File not allowed for download")
    
    file_path = run_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        file_path,
        filename=filename,
        media_type="application/json" if filename.endswith(".json") else "text/plain"
    )

@app.get("/filters/companies")
def get_companies_list(
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)")
):
    """Get list of all companies mentioned"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
    else:
        run_dir = get_latest_run_dir()
    
    # Load statistics
    stats_file = run_dir / "4_market_stats.json"
    stats = load_json_file(stats_file)
    
    companies = [c["name"] for c in stats.get("top_companies", [])]
    return {"companies": companies}

@app.get("/filters/drugs")
def get_drugs_list(
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)")
):
    """Get list of all drugs mentioned"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
    else:
        run_dir = get_latest_run_dir()
    
    # Load statistics
    stats_file = run_dir / "4_market_stats.json"
    stats = load_json_file(stats_file)
    
    drugs = [d["name"] for d in stats.get("top_drugs", [])]
    return {"drugs": drugs}

@app.get("/filters/signal_types")
def get_signal_types(
    run: Optional[str] = Query(None, description="Specific run timestamp (latest if not provided)")
):
    """Get list of all signal types"""
    
    # Get run directory
    if run:
        run_dir = DATA_DIR / run
    else:
        run_dir = get_latest_run_dir()
    
    # Load statistics
    stats_file = run_dir / "4_market_stats.json"
    stats = load_json_file(stats_file)
    
    signal_types = list(stats.get("signal_type_distribution", {}).keys())
    return {"signal_types": signal_types}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
