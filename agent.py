from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Dict, Any
import asyncio
from mcp_client import call_mcp
from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.checkpoint.memory import MemorySaver


# ---------------- STATE ---------------- #

class GraphState(TypedDict):
    user_id: int
    latest_profile: Dict[str, Any]
    risk_metrics: Dict[str, Any]
    eligibility: Dict[str, Any]
    eligible_products: list
    scenario_analysis: Dict[str, Any]
    final_decision: Dict[str, Any]


def clean_json(data):
    import math
    if isinstance(data, dict):
        return {k: clean_json(v) for k, v in data.items()}
    elif isinstance(data, list):
        return [clean_json(v) for v in data]
    elif isinstance(data, float):
        if math.isnan(data) or math.isinf(data):
            return None
        return data
    return data

# ---------------- APP INIT ---------------- #

async def create_app(graph):
    checkpointer = MemorySaver()   # ✔ No SQLite
    return graph.compile(checkpointer=checkpointer)


# ---------------- SAFE MCP ---------------- #

async def safe_call(tool, payload):
    try:
        result = await call_mcp(tool, payload)
        if isinstance(result, dict) and "error" in result:
            return {}
        return result
    except Exception:
        return {}


# ---------------- NODES ---------------- #

async def profile_node(state: GraphState):
    user_id = state["user_id"]
    profile = await safe_call("get_user_profile", {"user_id": user_id})
    profile = clean_json(profile)
    return {"latest_profile": profile}   # ✔ FIXED KEY


async def risk_node(state: GraphState):
    user_id = state["user_id"]
    risk_metrics = await safe_call("compute_risk_metrics", {"user_id": user_id})
    risk_metrics = clean_json(risk_metrics)
    print("RISK METRICS RAW:", risk_metrics)
    return {"risk_metrics": risk_metrics}


async def eligibility_node(state: GraphState):
    user_id = state["user_id"]
    eligibility = await safe_call("check_eligibility", {"user_id": user_id})
    eligibility = clean_json(eligibility)
    return {"eligibility": eligibility}


async def scenario_node(state: GraphState):
    user_id = state["user_id"]
    scenario = await safe_call("simulate_scenario", {
        "user_id": user_id,
        "shock": "income_drop"
    })
    scenario = clean_json(scenario)
    return {"scenario_analysis": scenario}


async def product_node(state: GraphState):
    user_id = state["user_id"]
    products = await safe_call("get_eligible_products", {"user_id": user_id})
    products = clean_json(products)
    return {"eligible_products": products.get("eligible_products", [])}


# ---------------- DECISION ---------------- #

async def decision_node(state: GraphState):

    risk = state.get("risk_metrics") or {}
    eligibility = state.get("eligibility") or {}
    products = state.get("eligible_products") or []

    decision = {
        "status": "UNKNOWN",
        "recommended_products": [],
        "reason": ""
    }

    # --- HARD SAFETY CHECK ---
    if not risk:
        return {"final_decision": {
            "status": "ERROR",
            "reason": "Missing risk data"
        }}

    # --- REJECTED ---
    if str(eligibility.get("eligible")) == "0":
        decision["status"] = "REJECTED"
        decision["reason"] = eligibility.get("reasons", ["Below threshold"])
        decision["recommended_products"] = ["Credit Repair Program"]

    # --- CAUTION ---
    elif risk.get("latest_risk") == "high":
        decision["status"] = "CAUTION"
        decision["reason"] = "High risk profile detected"

        secured = [p.get("name") for p in products if "Secured" in p.get("name", "")]
        decision["recommended_products"] = secured or ["Secured Loan against FD"]

    # --- APPROVED ---
    else:
        decision["status"] = "APPROVED"

        premium = [p.get("name") for p in products if "Premium" in p.get("name", "")]
        decision["recommended_products"] = premium or ["Standard Personal Loan"]
        
    print("FINAL STATE:", state)

    return {"final_decision": decision}


# ---------------- LLM SUMMARY ---------------- #

llm = ChatOllama(
    model="phi3.5",
    temperature=0.1,
    base_url="http://localhost:11434"
)


llm = ChatOllama(model="phi3.5", temperature=0.1, base_url = "http://localhost:11434")

async def summary_node(state: GraphState):
    print("--- Generating LLM Summary ---")
    #print("FINAL STATE:", state)
    
    decision = state.get("final_decision", {})
    risk = state.get("risk_metrics", {})
    recommended = ", ".join(decision.get("recommended_products", []))
    
    PROMPT = f"""
    ROLE: Senior Credit Officer.
    DECISION: {decision['status']}
    METRICS: DTI {risk['avg_dti']}, NPA {risk['npa_flag']}, Risk {risk['latest_risk']}.
    PRODUCT: {recommended}

    TASK: Write a 3-sentence maximum summary. 
    1. Direct Status: (e.g., "Application Cautioned.")
    2. Data Reason: (e.g., "DTI exceeds unsecured thresholds")
    3. Action: (e.g., "Proceeding with recommended products as a secured alternative.")

    STRICT RULES: 
    - NO introductory filler (e.g., "Based on my review...")
    - NO professional pleasantries.
    - Bullet points only for findings.
    """

    response = await llm.ainvoke([
        SystemMessage(content="You are a blunt, high-efficiency Credit Officer. Brevity is mandatory. Use maximum 60 words."),
        HumanMessage(content=PROMPT)
    ])

    # Explicitly update the dictionary
    updated_decision = {
        "status": decision.get("status"),
        "recommended_products": decision.get("recommended_products"),
        "reason": decision.get("reason"),
        "llm_explanation": response.content
    }
    
    return {"final_decision": updated_decision}


def route_after_decision(state):
    if state["final_decision"]["status"] == "CAUTION":
        return "scenario"
    return "product"

# ---------------- GRAPH ---------------- #

graph = StateGraph(GraphState)

graph.add_node("profile", profile_node)
graph.add_node("risk", risk_node)
graph.add_node("eligibility", eligibility_node)
graph.add_node("scenario", scenario_node)
graph.add_node("product", product_node)
graph.add_node("decision", decision_node)
graph.add_node("summary", summary_node)


# -------- PARALLEL START -------- #

graph.add_edge(START, "profile")
graph.add_edge(START, "risk")
graph.add_edge(START, "eligibility")


# -------- PROPER JOIN (CRITICAL FIX) -------- #

graph.add_edge(["risk", "eligibility"], "decision")


# -------- CONDITIONAL FLOW -------- #

graph.add_conditional_edges(
    "decision",
    route_after_decision,
    {
        "scenario": "scenario",
        "product": "product"
    }
)

graph.add_edge("scenario", "product")
graph.add_edge("product", "summary")
graph.add_edge("summary", END)


# ---------------- MAIN ---------------- #

if __name__ == "__main__":
    print("Agent ready")