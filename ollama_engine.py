# """
# =============================================================
# FILE: ollama_engine.py
# PURPOSE: AI-only recommendation engine using local Ollama (llama3).
#
# REPLACES the knowledge base entirely.
# Works for ANY product — not just hardcoded ones.
# =============================================================
# """
#
# import requests
# import json
# import re
#
# OLLAMA_URL = "http://localhost:11434/api/generate"
# MODEL      = "llama3"
#
#
# # ── Prompt builders ───────────────────────────────────────────────────────────
#
# def _prompt_single_product(product: str, priority_filter: str = "All") -> str:
#     priority_instruction = (
#         f"Only include items with priority: {priority_filter}."
#         if priority_filter != "All"
#         else "Include a mix of High, Medium, and Low priority items."
#     )
#     return f"""You are a product recommendation engine for an electronics retail store in India.
#
# A vendor sells: {product}
#
# Recommend 6 accessories or complementary products customers typically buy alongside a {product}.
# {priority_instruction}
#
# Respond ONLY with a valid JSON array. No explanation, no markdown, no extra text before or after.
#
# [
#   {{
#     "name": "Exact Product Name",
#     "reason": "One clear sentence why customers need this alongside {product}",
#     "avg_price": 1200,
#     "priority": "High"
#   }}
# ]
#
# Rules:
# - priority must be exactly one of: "High", "Medium", "Low"
# - avg_price must be a realistic integer in Indian Rupees
# - name must be specific (e.g. "USB-C Charging Cable" not just "Cable")
# - Return exactly 6 items
# """
#
#
# def _prompt_gap_finder(vendor_products: list[str]) -> str:
#     products_str = ", ".join(vendor_products)
#     return f"""You are a catalog gap analysis engine for an electronics retail store in India.
#
# The vendor currently sells: {products_str}
#
# Identify 8 high-value products this vendor is MISSING that customers buying the above items also need.
# These should be accessories, consumables, or complementary items NOT already in the vendor's list.
#
# Respond ONLY with a valid JSON array. No explanation, no markdown, no extra text.
#
# [
#   {{
#     "name": "Exact Product Name",
#     "reason": "Why this is a gap and what customer need it fills",
#     "avg_price": 1500,
#     "priority": "High",
#     "triggered_by": "Which product from the vendor list makes this relevant"
#   }}
# ]
#
# Rules:
# - priority must be exactly one of: "High", "Medium", "Low"
# - avg_price must be a realistic integer in Indian Rupees
# - triggered_by must be one of: {products_str}
# - Do NOT recommend products already in: {products_str}
# - Return exactly 8 items sorted by priority (High first)
# """
#
#
# # ── Core caller ───────────────────────────────────────────────────────────────
#
# def _call_ollama(prompt: str) -> list:
#     """
#     Sends prompt to Ollama, returns parsed JSON list.
#     Returns [] on any failure — caller handles the empty case.
#     """
#     try:
#         resp = requests.post(
#             OLLAMA_URL,
#             json={"model": MODEL, "prompt": prompt, "stream": False},
#             timeout=120,
#         )
#         resp.raise_for_status()
#         raw = resp.json().get("response", "")
#
#         # Robustly extract the JSON array even if model adds extra text
#         match = re.search(r"\[.*?\]", raw, re.DOTALL)
#         if not match:
#             return []
#
#         data = json.loads(match.group())
#         return data if isinstance(data, list) else []
#
#     except requests.exceptions.ConnectionError:
#         return []           # Ollama not running
#     except (json.JSONDecodeError, Exception):
#         return []           # Malformed response
#
#
# def _normalise(rec: dict, extra_keys: list[str] = None) -> dict | None:
#     """Ensure required keys exist and types are correct. Returns None if invalid."""
#     if not rec.get("name") or not rec.get("reason"):
#         return None
#     result = {
#         "name":      str(rec["name"]).strip(),
#         "reason":    str(rec["reason"]).strip(),
#         "avg_price": int(rec.get("avg_price", 500)),
#         "priority":  rec.get("priority", "Medium")
#                      if rec.get("priority") in ("High", "Medium", "Low")
#                      else "Medium",
#     }
#     for key in (extra_keys or []):
#         result[key] = rec.get(key, "")
#     return result
#
#
# # ── Public API ────────────────────────────────────────────────────────────────
#
# def check_ollama_status() -> bool:
#     """Returns True if Ollama server is reachable."""
#     try:
#         r = requests.get("http://localhost:11434", timeout=3)
#         return r.status_code == 200
#     except Exception:
#         return False
#
#
# def ai_recommend_for_product(product: str, priority_filter: str = "All") -> list:
#     """
#     Returns AI recommendations for a single product.
#     Optionally filters by priority: "High" | "Medium" | "Low" | "All"
#     """
#     prompt = _prompt_single_product(product, priority_filter)
#     raw    = _call_ollama(prompt)
#     recs   = [_normalise(r) for r in raw]
#     recs   = [r for r in recs if r]                  # remove None
#
#     # Apply priority filter client-side too (model sometimes ignores it)
#     if priority_filter != "All":
#         recs = [r for r in recs if r["priority"] == priority_filter]
#
#     return recs
#
#
# def ai_gap_recommendations(vendor_products: list[str]) -> list:
#     """
#     Returns AI-generated gap recommendations for the vendor's catalog.
#     Sorted High → Medium → Low.
#     """
#     prompt = _prompt_gap_finder(vendor_products)
#     raw    = _call_ollama(prompt)
#     recs   = [_normalise(r, extra_keys=["triggered_by"]) for r in raw]
#     recs   = [r for r in recs if r]
#
#     priority_order = {"High": 0, "Medium": 1, "Low": 2}
#     recs.sort(key=lambda x: priority_order.get(x["priority"], 9))
#     return recs


import requests
import json
import re
from typing import List

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3"


# ── Prompt builders ─────────────────────────────────────────

def _prompt_single_product(product: str, priority_filter: str = "All") -> str:
    priority_instruction = (
        f"Only include items with priority: {priority_filter}."
        if priority_filter != "All"
        else "Include a mix of High, Medium, and Low priority items."
    )

    return f"""You are a product recommendation engine for an electronics retail store in India.

A vendor sells: {product}

Recommend 6 accessories or complementary products customers typically buy alongside a {product}.
{priority_instruction}

Respond ONLY with a valid JSON array. No explanation.

[
  {{
    "name": "Exact Product Name",
    "reason": "One clear sentence why customers need this alongside {product}",
    "avg_price": 1200,
    "priority": "High"
  }}
]
"""


def _prompt_gap_finder(vendor_products: List[str]) -> str:
    products_str = ", ".join(vendor_products)

    return f"""You are a catalog gap analysis engine for an electronics retail store in India.

The vendor currently sells: {products_str}

Suggest 8 products they are missing.

Respond ONLY with JSON array:

[
  {{
    "name": "Product",
    "reason": "Why needed",
    "avg_price": 1500,
    "priority": "High",
    "triggered_by": "{products_str}"
  }}
]
"""


# ── Core caller ─────────────────────────────────────────────

def _call_ollama(prompt: str) -> list:
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={"model": MODEL, "prompt": prompt, "stream": False},
            timeout=60,
        )

        raw = resp.json().get("response", "")

        # 🔥 Extract JSON safely
        match = re.search(r"\[.*\]", raw, re.DOTALL)
        if not match:
            print("NO JSON FOUND:", raw)
            return []

        return json.loads(match.group())

    except Exception as e:
        print("OLLAMA ERROR:", e)
        return []


# ── Normalization ───────────────────────────────────────────

def _normalise(rec: dict, extra_keys=None):
    if not rec.get("name") or not rec.get("reason"):
        return None

    result = {
        "name": str(rec["name"]).strip(),
        "reason": str(rec["reason"]).strip(),
        "avg_price": int(rec.get("avg_price", 500)),
        "priority": rec.get("priority", "Medium")
        if rec.get("priority") in ("High", "Medium", "Low")
        else "Medium",
    }

    if extra_keys:
        for key in extra_keys:
            result[key] = rec.get(key, "")

    return result


# ── Public API ──────────────────────────────────────────────

def check_ollama_status() -> bool:
    try:
        r = requests.get("http://localhost:11434", timeout=3)
        return r.status_code == 200
    except:
        return False


def ai_recommend_for_product(product: str, priority_filter: str = "All") -> list:
    prompt = _prompt_single_product(product, priority_filter)
    raw = _call_ollama(prompt)

    recs = [_normalise(r) for r in raw]
    recs = [r for r in recs if r]

    if priority_filter != "All":
        recs = [r for r in recs if r["priority"] == priority_filter]

    return recs


def ai_gap_recommendations(vendor_products: List[str]) -> list:
    prompt = _prompt_gap_finder(vendor_products)
    raw = _call_ollama(prompt)

    recs = [_normalise(r, extra_keys=["triggered_by"]) for r in raw]
    recs = [r for r in recs if r]

    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    recs.sort(key=lambda x: priority_order.get(x["priority"], 9))

    return recs