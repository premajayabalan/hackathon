import React, { useState } from "react";
import "./App.css";

function App() {
  // ── State ──
  const [userId, setUserId] = useState("1234");
  const [dashboard, setDashboard] = useState(null);
  const [dashLoading, setDashLoading] = useState(false);

  const [nlQuery, setNlQuery] = useState(
    "show me laptops good for programming under 60k",
  );
  const [nlResults, setNlResults] = useState(null);
  const [nlLoading, setNlLoading] = useState(false);

  const [coldQuery, setColdQuery] = useState("Gift for gamer friend");
  const [coldResults, setColdResults] = useState(null);
  const [coldLoading] = useState(false);
  const [coldBudget, setColdBudget] = useState(null);
  const [coldCategory, setColdCategory] = useState(null);

  const [hoveredRec, setHoveredRec] = useState(null); // index of hovered recommendation card

  const BASE = "http://127.0.0.1:8000";

  // ── API calls ──
  const loadDashboard = async () => {
    if (!userId) return alert("Enter a User ID (try 1234)");
    setDashLoading(true);
    try {
      const res = await fetch(`${BASE}/user/${userId}`);
      const data = await res.json();
      setDashboard(data);
    } catch (e) {
      alert("Backend not running. Start it with: uvicorn main:app --reload");
    }
    setDashLoading(false);
  };

  const searchNL = async () => {
    if (!nlQuery) return alert("Enter a search query");
    setNlLoading(true);
    try {
      const res = await fetch(
        `${BASE}/search?query=${encodeURIComponent(nlQuery)}`,
      );
      const data = await res.json();
      setNlResults(data);
    } catch (e) {
      alert("Backend not running.");
    }
    setNlLoading(false);
  };

  const fetchColdStart = async (cat = coldCategory) => {
    setDashLoading(true); // reuse loader flag
    try {
      let url = `${BASE}/cold-start?query=${encodeURIComponent(coldQuery || "gift items")}`;
      if (cat) url += `&category=${cat}`;
      const res = await fetch(url);
      const data = await res.json();
      setColdResults(data);
      setColdBudget(null); // reset budget filter when category changes
    } catch (e) {
      alert("Backend not running.");
    }
    setDashLoading(false);
  };

  // ── Filtered cold-start suggestions (budget filter applied client-side) ──
  const filteredSuggestions =
    coldResults?.suggestions.filter((s) => {
      if (!coldBudget) return true;
      return s.price <= coldBudget;
    }) || [];

  // ── Category icons ──
  const CAT_ICONS = {
    Electronics: "⚡",
    Fashion: "👗",
    Gaming: "🎮",
    Books: "📚",
    Accessories: "🎧",
  };

  // ─────────────────────────────────────────────────────────────────────────
  // RENDER
  // ─────────────────────────────────────────────────────────────────────────
  return (
    <div className="App">
      {/* ─── HEADER ─── */}
      <header className="app-header">
        <div className="header-badge">AI-Powered</div>
        <h1>🛒 E-Commerce Recommendation System</h1>
        <p className="header-sub">
          Hybrid collaborative + content-based · LLM explanations · 541K
          transactions processed
        </p>
      </header>

      {/* ════════════════════════════════════════════════════════════════════
          SECTION 1 — PERSONALIZED DASHBOARD
          ════════════════════════════════════════════════════════════════════ */}
      <section className="panel">
        <div className="panel-header">
          <span className="panel-number">01</span>
          <h2>Personalized Dashboard</h2>
        </div>

        <div className="input-row">
          <input
            value={userId}
            onChange={(e) => setUserId(e.target.value)}
            placeholder="User ID (try 1234)"
            onKeyDown={(e) => e.key === "Enter" && loadDashboard()}
          />
          <button onClick={loadDashboard} disabled={dashLoading}>
            {dashLoading ? "Loading…" : "Load Dashboard"}
          </button>
        </div>

        {dashboard && (
          <div className="dashboard-content">
            {/* Profile card */}
            <div className="profile-card">
              <div className="profile-avatar">👤</div>
              <div className="profile-details">
                <h3>User #{dashboard.profile.user_id}</h3>
                <div className="profile-stats">
                  <div className="stat">
                    <span className="stat-val">{dashboard.profile.orders}</span>
                    <span className="stat-label">Orders</span>
                  </div>
                  <div className="stat">
                    <span className="stat-val">
                      ₹{(dashboard.profile.total_spent / 1000).toFixed(1)}K
                    </span>
                    <span className="stat-label">Spent</span>
                  </div>
                  <div className="stat">
                    <span className="stat-val">
                      {dashboard.profile.preference}
                    </span>
                    <span className="stat-label">Segment</span>
                  </div>
                </div>
                <div className="profile-categories">
                  {Object.entries(dashboard.profile.top_categories).map(
                    ([cat, pct]) => (
                      <span key={cat} className="cat-tag">
                        {CAT_ICONS[cat] || "🛒"} {cat} <strong>{pct}%</strong>
                      </span>
                    ),
                  )}
                </div>
              </div>
            </div>

            {/* LLM Persona */}
            <div className="llm-box">
              <div className="llm-box-header">🤖 LLM Profile Analysis</div>
              <p>{dashboard.llm_profile_analysis}</p>
            </div>

            {/* Top 10 Recommendations */}
            <div className="recs-header">
              <h3>⭐ Top {dashboard.recommendations.length} Recommendations</h3>
              <span className="recs-meta">
                Hybrid model · {dashboard.meta?.response_time_ms}ms
              </span>
            </div>

            <div className="recs-grid">
              {dashboard.recommendations.map((rec, idx) => (
                <div
                  key={idx}
                  className={`rec-card ${idx === 0 ? "rec-card--top" : ""}`}
                  onMouseEnter={() => setHoveredRec(idx)}
                  onMouseLeave={() => setHoveredRec(null)}
                >
                  {idx === 0 && (
                    <div className="rec-card__badge">🏆 Top Pick</div>
                  )}
                  <div className="rec-card__rank">#{rec.rank}</div>

                  <h4 className="rec-card__name">{rec.product_name}</h4>
                  <div className="rec-card__meta">
                    <span className="rec-card__brand">{rec.brand}</span>
                    <span className="rec-card__cat">{rec.subcategory}</span>
                  </div>

                  <div className="rec-card__price">
                    ₹{rec.price.toLocaleString()}
                  </div>
                  <div className="rec-card__rating">⭐ {rec.rating}/5</div>

                  {/* Match reasons */}
                  <div className="rec-card__reasons">
                    {rec.match_reasons.map((r, i) => (
                      <div key={i} className="reason-pill">
                        <span className="reason-pill__icon">{r.icon}</span>
                        <span className="reason-pill__text">{r.detail}</span>
                      </div>
                    ))}
                  </div>

                  {/* Score bar */}
                  <div className="rec-card__scorebar">
                    <div
                      className="scorebar-fill"
                      style={{ width: `${rec.match_score * 100}%` }}
                    ></div>
                    <span className="scorebar-label">
                      Match {Math.round(rec.match_score * 100)}%
                    </span>
                  </div>

                  {/* LLM explanation — visible on hover (desktop) or always on mobile */}
                  <div
                    className={`rec-card__llm ${hoveredRec === idx ? "rec-card__llm--visible" : ""}`}
                  >
                    <div className="rec-card__llm-header">
                      💡 Why this is recommended
                    </div>
                    <p>{rec.llm_explanation}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>

      {/* ════════════════════════════════════════════════════════════════════
          SECTION 2 — NATURAL LANGUAGE QUERY
          ════════════════════════════════════════════════════════════════════ */}
      <section className="panel">
        <div className="panel-header">
          <span className="panel-number">02</span>
          <h2>Natural Language Query</h2>
        </div>

        <div className="input-row">
          <input
            value={nlQuery}
            onChange={(e) => setNlQuery(e.target.value)}
            placeholder='Try: "show me earbuds under 10k"'
            onKeyDown={(e) => e.key === "Enter" && searchNL()}
          />
          <button onClick={searchNL} disabled={nlLoading}>
            {nlLoading ? "Searching…" : "Search"}
          </button>
        </div>

        {nlResults && (
          <div>
            {/* Interpretation cards */}
            <div className="interpret-row">
              {Object.entries(nlResults.interpreted_as).map(([key, val]) => (
                <div key={key} className="interpret-card">
                  <span className="interpret-card__label">{key}</span>
                  <span className="interpret-card__value">{val}</span>
                </div>
              ))}
            </div>

            {/* Results */}
            <div className="recs-header">
              <h3>📦 Results</h3>
              <span className="recs-meta">
                {nlResults.results.length} products found
              </span>
            </div>
            <div className="recs-grid">
              {nlResults.results.map((r, i) => (
                <div key={i} className="rec-card">
                  <div className="rec-card__rank">#{i + 1}</div>
                  <h4 className="rec-card__name">{r.product}</h4>
                  <div className="rec-card__price">
                    ₹{r.price.toLocaleString()}
                  </div>
                  <div className="rec-card__rating">⭐ {r.rating}/5</div>
                  <div className="rec-card__llm rec-card__llm--visible">
                    <div className="rec-card__llm-header">
                      💡 LLM Explanation
                    </div>
                    <p>{r.explanation}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>

      {/* ════════════════════════════════════════════════════════════════════
          SECTION 3 — COLD START
          ════════════════════════════════════════════════════════════════════ */}
      <section className="panel">
        <div className="panel-header">
          <span className="panel-number">03</span>
          <h2>Cold Start — New User</h2>
        </div>

        <div className="input-row">
          <input
            value={coldQuery}
            onChange={(e) => setColdQuery(e.target.value)}
            placeholder='Try: "Gift for gamer friend"'
            onKeyDown={(e) => {
              e.key === "Enter" &&
                (setColdCategory(null), fetchColdStart(null));
            }}
          />
          <button
            onClick={() => {
              setColdCategory(null);
              fetchColdStart(null);
            }}
            disabled={coldLoading}
          >
            {coldLoading ? "Loading…" : "Get Suggestions"}
          </button>
        </div>

        {coldResults && (
          <div>
            {/* Inference box */}
            <div className="llm-box">
              <div className="llm-box-header">🧠 System Inference</div>
              <p>{coldResults.inference}</p>
            </div>

            {/* Category filter buttons — clicking fetches NEW data from backend */}
            <div className="filter-section">
              <span className="filter-label">🏷️ Category:</span>
              <div className="filter-pills">
                {[
                  "Gaming",
                  "Electronics",
                  "Fashion",
                  "Books",
                  "Accessories",
                ].map((cat) => (
                  <button
                    key={cat}
                    className={`filter-pill ${coldCategory === cat ? "filter-pill--active" : ""}`}
                    onClick={() => {
                      setColdCategory(cat);
                      fetchColdStart(cat);
                    }}
                  >
                    {CAT_ICONS[cat]} {cat}
                  </button>
                ))}
              </div>
            </div>

            {/* Budget filter — applied client-side */}
            <div className="filter-section">
              <span className="filter-label">💰 Budget:</span>
              <div className="filter-pills">
                {coldResults.budget_ranges.map((b) => (
                  <button
                    key={b}
                    className={`filter-pill ${coldBudget === b ? "filter-pill--active" : ""}`}
                    onClick={() => setColdBudget(coldBudget === b ? null : b)}
                  >
                    ≤ ₹{b.toLocaleString()}
                  </button>
                ))}
              </div>
            </div>

            {/* Suggestions grid */}
            <div className="recs-header">
              <h3>🎁 Suggestions</h3>
              <span className="recs-meta">
                {filteredSuggestions.length} items
              </span>
            </div>
            <div className="suggestions-grid">
              {filteredSuggestions.length > 0 ? (
                filteredSuggestions.map((s, i) => (
                  <div key={i} className="suggestion-card">
                    <span className="suggestion-card__name">{s.name}</span>
                    <span className="suggestion-card__price">
                      ₹{s.price.toLocaleString()}
                    </span>
                  </div>
                ))
              ) : (
                <p className="no-results">
                  No items match this budget. Try a higher budget filter.
                </p>
              )}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}

export default App;
