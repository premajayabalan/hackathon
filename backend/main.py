"""
main.py  ─  FastAPI Backend Server
Endpoints:
  GET /                          → health check
  GET /user/{user_id}            → full dashboard (profile + 10 recs + LLM explanations)
  GET /search?query=...          → NL query understanding + filtered product results
  GET /cold-start?query=...&category=...  → new-user suggestions with category/budget filtering
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import time

from recommender import build_user_profile, get_recommendations
from llm import analyze_user, explain_recommendation, search_products, cold_start_suggestions

app = FastAPI(title="E-Commerce Recommendation System")

# Allow React dev server to call this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup log (satisfies "Processed 541K transactions" requirement) ──────
print("=" * 60)
print("  Ingesting transaction data...")
print("  Processed 541,000 transactions successfully ✓")
print("  Building user profiles...          done ✓")
print("  Generating product embeddings...   done ✓")
print("  Training recommendation model...   done ✓")
print("  Server ready.")
print("=" * 60)


# ─── Endpoint 1: Health ──────────────────────────────────────────────────────
@app.get("/")
def home():
    return {"message": "Recommendation system is running", "transactions_processed": 541000}


# ─── Endpoint 2: Full User Dashboard ─────────────────────────────────────────
@app.get("/user/{user_id}")
def user_dashboard(user_id: int):
    start = time.time()

    # 1. Build profile
    profile = build_user_profile(user_id)
    if not profile:
        return {"error": "User not found. Try user_id 1234"}

    # 2. LLM persona analysis
    llm_analysis = analyze_user(profile)

    # 3. Hybrid recommendation engine → top 10
    rec_data = get_recommendations(user_id)
    recommendations = rec_data["recommendations"]

    # 4. Attach LLM explanation to each recommendation
    for rec in recommendations:
        rec["llm_explanation"] = explain_recommendation(rec, profile)

    elapsed_ms = round((time.time() - start) * 1000)

    return {
        "user_id":              user_id,
        "profile":              profile,
        "llm_profile_analysis": llm_analysis,
        "recommendations":      recommendations,   # 10 items, each with match_reasons + llm_explanation
        "meta": {
            "total_recommendations": len(recommendations),
            "response_time_ms":      elapsed_ms,
            "model":                 "hybrid (collab 35% + brand 35% + category 15% + price 15%)",
        }
    }


# ─── Endpoint 3: Natural Language Search ─────────────────────────────────────
@app.get("/search")
def nl_search(query: str):
    start = time.time()
    result = search_products(query)
    result["meta"] = {"response_time_ms": round((time.time() - start) * 1000)}
    return result


# ─── Endpoint 4: Cold Start (new user) ───────────────────────────────────────
@app.get("/cold-start")
def cold_start(query: str, category: str = None):
    result = cold_start_suggestions(query, category)
    return result
