from mcp.server.fastmcp import FastMCP
import pandas as pd
import numpy as np

mcp = FastMCP("credit_risk_assessment")

df = pd.read_csv("data/final_financial_dataset_200k.csv")

def _get_user_df(user_id: int):
    user_df = df[df["user_id"] == user_id]
    
    if user_df.empty:
        return None, {"error": "User not found"}
    
    return user_df, None

def _get_latest_user(user_id: int):
    user_df, error = _get_user_df(user_id)
    
    if error:
        return None, error
    
    latest = user_df.iloc[-1].replace({np.nan: None}).to_dict()
    return latest, None

@mcp.tool()
def get_user_profile(user_id: int):
    latest, error = _get_latest_user(user_id)
    
    if error:
        return error

    
    return latest.to_dict()

@mcp.tool()
def get_credit_history(user_id: int):
    user_df, error = _get_user_df(user_id)
    
    if error:
        return error
    
    return user_df.to_dict(orient="records")

@mcp.tool()
def compute_risk_metrics(user_id: int):
    user_df, error = _get_user_df(user_id)
    
    if error:
        return error
    
    # Calculate metrics directly on the Pandas Series
    max_enquiries = user_df["num_enquiries"].max()
    avg_dti = round(user_df["dti_ratio"].mean(), 2)
    max_dti = round(user_df["dti_ratio"].max(), 2)
    
    # Now convert what you actually need for the response
    dti_trend = user_df["dti_ratio"].tolist()
    risk_score = user_df["risk_label"].iloc[-1]
    
    return {
        "latest_risk": risk_score,
        "dti_trend": dti_trend,
        "avg_dti": float(avg_dti),
        "max_dti": float(max_dti),
        "enquiry_trend": int(max_enquiries),
        "npa_flag": int(user_df["npa_flag"].max()), 
        "suit_filed_flag": int(user_df["suit_filed_flag"].max())
    }

@mcp.tool()
def check_eligibility(user_id: int):
    latest, error = _get_latest_user(user_id)
    
    if error:
        return error
    
    reasons = []
    
    if latest["monthly_income"] < 30000:
        reasons.append("Low income")
    if latest["cibil_score"] < 650:
        reasons.append("Low credit score")
    if latest["dti_ratio"] > 0.7:
        reasons.append("High debt-to-income ratio")
    if latest["npa_flag"] == 1:
        reasons.append("NPA history")
    if latest["num_enquiries"] > 8:
        reasons.append("Credit hungry tendency")
    if latest["risk_label"] == "high":
        reasons.append("High risk profile")
    if latest['suit_filed_flag'] == 1:
        reasons.append("Already in legal trouble due to non repayment of loans")
    
    return {
        "eligible": len(reasons) == 0,
        "reasons" : reasons,
        "summary": "Eligible" if len(reasons) == 0 else f"Not Eligible due to these reasons: {{', '.join(reasons)}}"}


@mcp.tool()
def simulate_scenario(user_id: int, shock: str):
    latest, error = _get_latest_user(user_id)
    
    if error:
        return error
    
    income = latest["monthly_income"]
    emi = latest["estimated_emi"]
    
    if shock == "income_drop":
        income *= 0.7
    elif shock == "job_loss":
        income *= 0.4
    elif shock == "rate_hike":
        emi *= 1.2
    else:
        return {"error": "Invalid shock"}
    
    new_dti = emi / max(income, 1)
    
    return {
        "new_dti": round(new_dti, 2),
        "risk_level": "high" if new_dti > 0.5 else "medium" if new_dti > 0.35 else "low"
    }

@mcp.tool()
def get_loan_products():
    LOAN_PRODUCTS = [
    {
        "name": "Basic Personal Loan",
        "interest": 14.0,
        "min_income": 30000,
        "max_dti": 0.7,
        "min_cibil": 650,
        "npa_flag": 0,
        "suit_filed_flag": 0,
        "risk_label": ["medium", "low"],
        "description": "Standard unsecured personal loan for customers with steady income."
    },
    {
        "name": "Standard Personal Loan",
        "interest": 12.5,
        "min_income": 50000,
        "max_dti": 0.6,
        "min_cibil": 650,
        "npa_flag": 0,
        "suit_filed_flag": 0,
        "risk_label": ["medium", "low"],
        "description": "Competitive unsecured loan for moderate-income earners."
    },
    {
        "name": "Premium Personal Loan",
        "interest": 10.0,
        "min_income": 75000,
        "max_dti": 0.5,
        "min_cibil": 750,
        "npa_flag": 0,
        "suit_filed_flag": 0,
        "risk_label": ["low"],
        "description": "Exclusive low-interest loan for high-credit-score customers."
    }, 
    {
        "name": "Gold Personal Loan",
        "interest": 9.0,
        "min_income": 100000,
        "max_dti": 0.5,
        "npa_flag": 0,
        "suit_filed_flag": 0,
        "min_cibil": 750,
        "risk_label": ["low"],
        "description": "Best-in-class rates for premium banking customers."
    },
    {
        "name": "Secured Loan against FD",
        "interest": 8.5,  # Usually repo rate + spread
        "min_income": 0,
        "max_dti": 0.8,  
        "min_cibil": 600,     
        "npa_flag": 0,
        "suit_filed_flag": 0,
        "risk_label": ["high", "medium", "low"],
        "description": "Instant approval against your Fixed Deposit. High approval rate regardless of credit score."
    },
    {
        "name": "Micro-loan for Credit Building",
        "interest": 18.0, 
        "min_income": 15000,
        "max_dti": 0.8,
        "min_cibil": 600,
        "npa_flag": 0,
        "suit_filed_flag": 0,
        "risk_label": ["high", "medium"],
        "description": "Small-ticket loan designed to help improve credit utilization and payment history."
    },
    {
        "name": "Credit Repair Program",
        "interest": 0.0,    
        "min_income": 0,
        "max_dti": 2.0,
        "min_cibil": 300,
        "npa_flag": 1,    
        "suit_filed_flag": 1,
        "risk_label": ["high"],
        "description": "Professional guidance to settle outstanding debts and remove negative remarks from CIBIL."
    }
]
    return LOAN_PRODUCTS
    
@mcp.tool()
def get_eligible_products(user_id: int):
    latest, error = _get_latest_user(user_id)
    
    if error:
        return error
    
    eligible_products = []
    
    for product in get_loan_products():
        if (
            latest["monthly_income"] >= product["min_income"] and
            latest["dti_ratio"] <= product["max_dti"] and
            latest["cibil_score"] >= product["min_cibil"] and
            latest["npa_flag"] <= product["npa_flag"] and
            latest["suit_filed_flag"] <= product["suit_filed_flag"] and 
            latest["risk_label"] in product["risk_label"] 
        ):
            eligible_products.append(product)
    
    return {
        "eligible_products": eligible_products,
        "count": len(eligible_products)
    }

if __name__ == "__main__":
    mcp.run()


