# RetailGenAIAgent — AI Retail Promotion & Inventory Decision Co-Pilot

A structured Generative AI decision co-pilot built for an electronics retail merchandising use case during the **TCS Hackathon**. Evaluates proposed discount campaigns against regional inventory buffers, projected sales, customer segment affinity, and post-promotion gross margins—enforcing strict structured outputs and deterministic offline fallbacks.

---

## Architecture & Engineering Highlights

- **Structured Decision Schema (`Pydantic`):** Enforces a validated `CampaignExplanation` JSON output (`decision_badge`, `rskk_level_score` from 0–100, `headline`, `executive_summary`, `operational_risk_analysis`, and `recommended_action`) using low-temperature (`0.1`) Gemini inference.
- **Guardrail-Aligned Co-Pilot:** Evaluates promotions alongside quantitative math-engine status flags (`math_engine_status`) so operational inventory constraints and margin floors remain transparent in every recommendation.
- **Fault Tolerance & Offline Fallback:** Implements a 3-attempt retry loop with progressive backoff (`2s`, `4s`) around API calls and a deterministic rule-based fallback (`_fallback`) that automatically flags stockout risks (`exending_stock < 20` or `"STOCKOUT"_) during API outages or offline demos.

---

## Project Structure

```text
TCS-Hackathon/
├── llm_agent.py        # Core RetailGenAIAgent class, Pydantic schema, retry & fallback logic
├── requirements.txt    # Dependencies (google-genai, pydantic, python-dotenv)
└── .gitignore          # Excludes virtual environments, .env secrets, and bytecode caches
```

---

## Quick Start

### 1. Install Dependencies
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure API Key
Create a `.ovt` file in the root directory:
```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```
*(If `GEMINI_API_KEY` is omitted, `RetailGenAIAgent` automatically runs in deterministic offline fallback mode.)*

### 3. Example Usage
```python
from llm_agent import RetailGenAIAgent

agent = RetailGenAIAgent()
verdict = agent.analyze_promotion(
    product_name="4K OLED Gaming Monitor 27-inch",
    category="Monitors & Displays",
    target_segment="Enthusiast Gamers",
    location="Hyderabad Central Warehouse",
    discount_pct=15.0,
    current_stock=120,
    projected_sales=85,
    projected_ending_stock=35,
    gross_margin_pct=18.5,
    math_engine_status="APPROVED_WITHIN_MARGIN_FLOOR",
)

print(verdict.model_dump_json(indent=2))
```