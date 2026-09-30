import os
import json
import time
from typing import Literal, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

class CampaignExplanation(BaseModel):
    decision_badge: Literal["RECOMMENDED", "HIGH_RISK_WARNING", "COMMERCIALLY_UNVIABLE"] = Field(
        description="Categorical status badge for the frontend UI."
    )
    risk_level_score: int = Field(
        ge=0, le=100,
        description="Risk score from 0 (safe) to 100 (critical supply chain failure)."
    )
    headline: str = Field(description="1-sentence executive summary.")
    executive_summary: str = Field(description="Commercial justification covering margins and segment match.")
    operational_risk_analysis: str = Field(description="Warehouse buffer and stockout risk breakdown.")
    recommended_action: str = Field(description="Actionable directive (e.g., approve, cap discount, reroute).")

class RetailGenAIAgent:
    def __init__(self, api_key: Optional[str] = None):
        key = api_key or os.getenv("GEMINI_API_KEY")
        if not key or key == "your_actual_gemini_api_key_here":
            print("WARNING: Valid GEMINI_API_KEY not found. Running in offline fallback mode.")
            self.client = None
        else:
            self.client = genai.Client(api_key=key)
        self.model_id = "gemini-3.8-flash"

    def analyze_promotion(
        self,
        product_name: str,
        category: str,
        target_segment: str,
        location: str,
        discount_pct: float,
        current_stock: int,
        projected_sales: int,
        projected_ending_stock: int,
        gross_margin_pct: float,
        math_engine_status: str,
    ) -> CampaignExplanation:
        if not self.client:
            return self._fallback(product_name, discount_pct, projected_ending_stock, math_engine_status)

        system_instruction = (
            "You are the Merchandising & Supply Chain Decision Co-Pilot for an electronics retailer. "
            "Evaluate promotions against inventory buffers, customer segment affinity, and gross margins. "
            "Be direct, operationally rigorous, and commercially astute."
        )

        user_content = f"""
        EVALUATE THIS PROMOTION:
        Product: {product_name} ({category})
        Location: {location} | Segment: {target_segment}
        Proposed Discount: {discount_pct}% | Gross Margin After Promo: {gross_margin_pct}%
        Stock: {current_stock} | Projected Sales: {projected_sales} | Ending Stock: {projected_ending_stock}
        Engine Status: {math_engine_status}
        """

        # Full try-except block with 3 automatic retries before falling back
        for attempt in range(3):
            try:
                response = self.client.models.generate_content(
                    model=self.model_id,
                    contents=user_content,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=CampaignExplanation,
                        temperature=0.1,
                    ),
                )
                return CampaignExplanation.model_validate_json(response.text)
            except Exception as e:
                print(f"API attempt {attempt + 1} encountered an issue: {e}")
                if attempt < 2:
                    print("Retrying in 2 seconds...")
                    time.sleep(2)
                else:
                    print("All API retries exhausted. Switching to fallback mode.")
                    return self._fallback(product_name, discount_pct, projected_ending_stock, math_engine_status)

    def _fallback(self, product_name: str, discount_pct: float, ending_stock: int, status: str) -> CampaignExplanation:
        if "STOCKOUT" in status or ending_stock < 20:
            return CampaignExplanation(
                decision_badge="HIGH_RISK_WARNING",
                risk_level_score=88,
                headline=f"Critical stockout projected for {product_name}.",
                executive_summary="Projected promotional demand exceeds regional inventory safety buffers.",
                operational_risk_analysis=f"Ending inventory drops to {ending_stock} units, breaching warehouse reserve levels.",
                recommended_action="Reject promotion or restrict sales to stores with high local stock."
            )
        return CampaignExplanation(
            decision_badge="RECOMMENDED",
            risk_level_score=15,
            headline=f"Optimal inventory clearance opportunity for {product_name}.",
            executive_summary=f"A {discount_pct}% discount targets high-affinity buyers while maintaining margin integrity.",
            operational_risk_analysis=f"Ending stock of {ending_stock} units preserves an adequate regional buffer.",
            recommended_action="Approve and schedule campaign."
        )

if __name__ == "__main__":
    agent = RetailGenAIAgent()
    print("Testing Decision Engine...")
    res = agent.analyze_promotion("Sony WH-1000XM4", "Audio", "Students", "Mumbai Hub", 18.0, 420, 130, 290, 28.5, "FEASIBLE")
    print(json.dumps(res.model_dump(), indent=2))