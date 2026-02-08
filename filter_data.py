"""
Hard Filter - Remove errors and clean scraped data
Removes failed scrapes, duplicates, and low-quality content
"""
import json
import argparse
from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict


def is_error_article(article: Dict[str, Any]) -> bool:
    """Check if article is an error/failed scrape"""
    # Check for error titles
    error_titles = ["FEED_ERROR", "WEBSITE_ERROR", "SOURCE_ERROR", "ARTICLE_ERROR"]
    if article.get("title", "") in error_titles:
        return True
    
    # Check for error content
    content = article.get("content_text", "")
    if content.startswith("[ERROR"):
        return True
    
    # Check if content is too short (likely failed extraction)
    if len(content.strip()) < 100:
        return True
    
    return False


def is_low_quality(article: Dict[str, Any]) -> bool:
    """Check if article is low quality"""
    content = article.get("content_text", "")
    title = article.get("title", "")
    
    # Too short
    if len(content) < 200:
        return True
    
    # No meaningful title
    if not title or title.startswith("http"):
        return True
    
    # Content has too many repeated lines (boilerplate)
    lines = content.split('\n')
    unique_lines = set(lines)
    if len(lines) > 20 and len(unique_lines) / len(lines) < 0.5:
        return True
    
    return False


def remove_duplicates(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Remove duplicate articles based on URL"""
    seen_urls = set()
    unique_articles = []
    
    for article in articles:
        url = article.get("url", "")
        if url and url not in seen_urls:
            seen_urls.add(url)
            unique_articles.append(article)
    
    return unique_articles


def calculate_quality_score(article: Dict[str, Any]) -> float:
    """Calculate quality score (0-1) for an article"""
    score = 1.0
    
    # Penalize short content
    content_length = len(article.get("content_text", ""))
    if content_length < 500:
        score -= 0.3
    elif content_length < 1000:
        score -= 0.1
    
    # Reward proper metadata
    if article.get("published"):
        score += 0.1
    if article.get("author"):
        score += 0.1
    
    # Penalize missing title
    if not article.get("title") or article.get("title").startswith("http"):
        score -= 0.3
    
    return max(0.0, min(1.0, score))


def filter_articles(
    articles: List[Dict[str, Any]], 
    min_quality_score: float = 0.5
) -> Dict[str, Any]:
    """
    Filter articles and return statistics
    
    Returns:
        dict with 'filtered_articles', 'stats', and 'removed'
    """
    stats = {
        "total_input": len(articles),
        "errors_removed": 0,
        "low_quality_removed": 0,
        "duplicates_removed": 0,
        "quality_filtered": 0,
        "final_count": 0,
        "sources_breakdown": defaultdict(int),
        "categories": defaultdict(int)
    }
    
    # Track removed articles for debugging
    removed = {
        "errors": [],
        "low_quality": [],
        "duplicates": [],
        "below_threshold": []
    }
    
    # Step 1: Remove errors
    clean_articles = []
    for article in articles:
        if is_error_article(article):
            stats["errors_removed"] += 1
            removed["errors"].append({
                "url": article.get("url"),
                "title": article.get("title"),
                "reason": "Error in scraping"
            })
        else:
            clean_articles.append(article)
    
    # Step 2: Remove low quality
    quality_articles = []
    for article in clean_articles:
        if is_low_quality(article):
            stats["low_quality_removed"] += 1
            removed["low_quality"].append({
                "url": article.get("url"),
                "title": article.get("title"),
                "reason": "Low quality content"
            })
        else:
            quality_articles.append(article)
    
    # Step 3: Remove duplicates
    before_dedup = len(quality_articles)
    deduplicated = remove_duplicates(quality_articles)
    stats["duplicates_removed"] = before_dedup - len(deduplicated)
    
    # Step 4: Calculate quality scores and filter
    scored_articles = []
    for article in deduplicated:
        quality_score = calculate_quality_score(article)
        article["quality_score"] = quality_score
        
        if quality_score >= min_quality_score:
            scored_articles.append(article)
            stats["sources_breakdown"][article.get("source_feed", "unknown")] += 1
        else:
            stats["quality_filtered"] += 1
            removed["below_threshold"].append({
                "url": article.get("url"),
                "title": article.get("title"),
                "score": quality_score,
                "reason": f"Quality score {quality_score:.2f} below threshold {min_quality_score}"
            })
    
    stats["final_count"] = len(scored_articles)
    
    return {
        "filtered_articles": scored_articles,
        "stats": dict(stats),
        "removed": removed
    }


def main():
    parser = argparse.ArgumentParser(description="Filter and clean scraped articles")
    parser.add_argument("--input", required=True, help="Input JSON file (raw scraped data)")
    parser.add_argument("--output", default="filtered_articles.json", help="Output JSON file")
    parser.add_argument("--min-quality", type=float, default=0.5, help="Minimum quality score (0-1)")
    parser.add_argument("--stats-output", default="filter_stats.json", help="Statistics output file")
    parser.add_argument("--removed-output", default="removed_articles.json", help="Removed articles log")
    
    args = parser.parse_args()
    
    # Load input
    print(f"Loading data from {args.input}...")
    with open(args.input, 'r', encoding='utf-8') as f:
        articles = json.load(f)
    
    # Filter
    print(f"Filtering {len(articles)} articles...")
    result = filter_articles(articles, min_quality_score=args.min_quality)
    
    # Save filtered articles
    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result["filtered_articles"], f, ensure_ascii=False, indent=2)
    
    # Save statistics
    stats = result["stats"]
    stats["processing_date"] = datetime.now().isoformat()
    stats["filter_threshold"] = args.min_quality
    
    with open(args.stats_output, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    
    # Save removed articles log
    with open(args.removed_output, 'w', encoding='utf-8') as f:
        json.dump(result["removed"], f, ensure_ascii=False, indent=2)
    
    # Print summary
    print("\n" + "="*60)
    print("FILTERING SUMMARY")
    print("="*60)
    print(f"Total input articles:      {stats['total_input']}")
    print(f"Errors removed:            {stats['errors_removed']}")
    print(f"Low quality removed:       {stats['low_quality_removed']}")
    print(f"Duplicates removed:        {stats['duplicates_removed']}")
    print(f"Below quality threshold:   {stats['quality_filtered']}")
    print(f"Final article count:       {stats['final_count']}")
    print(f"Success rate:              {stats['final_count']/stats['total_input']*100:.1f}%")
    print("="*60)
    print(f"\n✓ Filtered articles saved to: {args.output}")
    print(f"✓ Statistics saved to: {args.stats_output}")
    print(f"✓ Removed articles log: {args.removed_output}")


if __name__ == "__main__":
    main()
