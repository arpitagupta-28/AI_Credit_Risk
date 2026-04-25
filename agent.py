from langgraph.graph import StateGraph,START, END
from typing import TypedDict, List, Dict, Any
import json
import asyncio
from mcp_client import call_mcp
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import SystemMessage, HumanMessage


class GraphState(TypedDict):
    user_id : int
    latest_profile: Dict[str, Any]
    risk_metrics: Dict[str, Any]
    eligibility: Dict[str, Any]
    eligible_products: Dict[str, Any]
    scenario_analysis: Dict[str, Any]
    final_decision: Dict[str, Any]


# def sync_call_mcp(tool_name: str, payload: dict):
#     result_str = asyncio.run(call_mcp(tool_name, payload))
#     return json.loads(result_str)


async def safe_call(tool, payload):
    result = await call_mcp(tool, payload)
    
    if isinstance(result, dict) and "error" in result:
        return {"error": result["error"], "tool": tool}
    
    return result


async def profile_node(state: GraphState):
    user_id = state["user_id"]
    
    profile = await safe_call("get_user_profile", {"user_id": user_id})
    
    return {"profile": profile}


async def risk_node(state: GraphState):
    user_id = state["user_id"]
    
    risk_metrics = await safe_call("compute_risk_metrics", {"user_id": user_id})
    
    return {"risk_metrics": risk_metrics}

async def wait_node(state: GraphState):
    return state

async def eligibility_node(state: GraphState):
    user_id = state["user_id"]
    
    eligibility = await safe_call("check_eligibility", {"user_id": user_id})
    
    return {"eligibility": eligibility}

async def scenario_node(state: GraphState):
    user_id = state["user_id"]
    
    scenario = await safe_call("simulate_scenario", {
        "user_id": user_id,
        "shock": "income_drop"
    })
    
    return {"scenario_analysis": scenario}

async def product_node(state: GraphState):
    user_id = state["user_id"]
    
    products = await safe_call("get_eligible_products", {"user_id": user_id})
    
    return {"eligible_products": products['eligible_products']}

async def decision_node(state: GraphState):
    # Use .get() with empty fallbacks to prevent crashes
    eligibility = state.get("eligibility") or {}
    risk = state.get("risk_metrics") or {}
    # If safe_call returns a string, we need to handle that
    products_data = state.get("eligible_products") or []
    
    # Ensure catalog is a list we can iterate over
    catalog = products_data if isinstance(products_data, list) else []
    
    decision = {"status": "UNKNOWN", "recommended_products": [], "reason": ""}
    
    # 1. REJECTED
    if str(eligibility.get("eligible")) == "0":
        decision["status"] = "REJECTED"
        decision["reason"] = eligibility.get("reasons", ["Score below threshold"])
        decision["recommended_products"] = ["Credit Repair Program"]

    # 2. CAUTION
    elif risk.get("latest_risk") == "high":
        decision["status"] = "CAUTION"
        decision["reason"] = "High risk profile detected"
        # Filter logic
        found = [p.get("name") for p in catalog if "Secured" in p.get("name", "")]
        decision["recommended_products"] = found if found else ["Secured Loan against FD"]

    # 3. APPROVED
    else:
        decision["status"] = "APPROVED"
        found = [p.get("name") for p in catalog if "Premium" in p.get("name", "")]
        decision["recommended_products"] = found if found else ["Standard Personal Loan"]
    
    return {"final_decision": decision}

llm = ChatOllama(model="phi3.5", temperature=0.1,
                 top_p=0.25, OLLAMA_KEEP_ALIVE=-1)

async def summary_node(state: GraphState):
    print("--- Generating LLM Summary ---")
    
    decision = state.get("final_decision", {})
    risk = state.get("risk_metrics", {})
    recommended = ", ".join(decision.get("recommended_products", []))
    
    PROMPT = f"""
    ROLE: Senior Credit Officer.
    DECISION: {decision['status']}
    METRICS: DTI {risk['avg_dti']}, Risk {risk['latest_risk']}.
    PRODUCT: {recommended}

    TASK: Write a 3-sentence maximum summary. 
    1. Direct Status: (e.g., "Application Cautioned.")
    2. Data Reason: (e.g., "DTI of {risk['avg_dti']} exceeds unsecured thresholds.")
    3. Action: (e.g., "Proceeding with {recommended} as a secured alternative.")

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

async def should_run_scenario(state: GraphState):
    risk = state["risk_metrics"]
    
    if risk["latest_risk"] == "high":
        return "scenario"
    
    return "product"


# Graph creation and node creation
graph = StateGraph(GraphState)
graph.add_node("profile", profile_node)
graph.add_node("risk", risk_node)
graph.add_node("wait", wait_node)
graph.add_node("eligibility", eligibility_node)
graph.add_node("scenario", scenario_node)
graph.add_node("product", product_node)
graph.add_node("decision", decision_node)
graph.add_node("summary", summary_node)

# # Deciding the flow of the graph
# graph.set_entry_point("profile")
# graph.add_edge("profile", "risk")
# graph.add_edge("risk", "eligibility")
# graph.add_conditional_edges(
#     "eligibility",
#     should_run_scenario,
#     {
#         "scenario": "scenario",
#         "product": "product"
#     })
# graph.add_edge("scenario", "product")
# graph.add_edge("product", "decision")
# graph.add_edge("decision", "summary")
# graph.add_edge("summary", END)

graph.set_entry_point("profile")
graph.add_edge(START, "profile")
graph.add_edge(START, "risk")
graph.add_edge(START, "eligibility")
graph.add_edge("risk", "wait")
graph.add_edge("eligibility", "wait")
graph.add_conditional_edges("wait",
    should_run_scenario,
    {
        "scenario": "scenario",
        "product": "product"
    }
)
graph.add_edge("scenario", "product")
graph.add_edge("product", "decision")
graph.add_edge("decision", "summary")
graph.add_edge("summary", END)

app = graph.compile()

if __name__ == "__main__":
    print("Logic running to complete")
    