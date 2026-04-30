import streamlit as st
import requests
import asyncio
from evaluation import run_metrics
from agent import create_app, graph

st.set_page_config(page_title="Credit Risk Dashboard", layout="centered")

st.title("Your personal Credit Risk dashboard")

user_id = st.number_input("Enter your User ID", min_value=1, max_value=200000, step=1)

if st.button("Get Credit Risk Assessment"):
    with st.spinner("Fetching your credit risk assessment..."):
        try:
            response = requests.post("http://localhost:8000/assess", json={"user_id": user_id})
            if response.status_code == 200:
                data = response.json()
                
                # --- FIX START ---
                # Extract the nested decision dictionary
                decision_data = data.get("final_decision", {})
                
                status = decision_data.get("status")  # Look inside decision_data, not data
                explanation = decision_data.get("llm_explanation", "No summary available.")
                reasons = decision_data.get("reason", "No specific reasons provided")
                # --- FIX END ---

                if status == "APPROVED":
                    st.success(f"Status: {status}")
                elif status == "REJECTED":
                    st.error(f"Status: {status}")
                else:
                    st.warning(f"Status: {status}")

                # Show Reasons
                st.subheader("Key Findings")
                products = decision_data.get("recommended_products", [])
                if isinstance(reasons, list):
                    for reason in reasons:
                        st.write(f"- {reason}")
                else:
                    st.write(f"- {reasons}")
                products = decision_data.get("recommended_products", [])
                if products:
                    st.write("**Suggested Products:**")
                    st.write(", ".join(products))

                # Show the LLM Summary
                st.subheader("Officer's Summary")
                st.info(explanation)
                        
            else:
                st.error("Error: Could not connect to the Risk API.")
        except Exception as e:
            st.error(f"Connection failed: {e}")
        
@st.cache_resource
def get_app():
    return asyncio.run(create_app(graph))

app = get_app()
    
if st.sidebar.button("Check result accuracy"):
    with st.spinner("Analyzing historical faithfulness..."):
        # You would import and call your eval logic here
        stats = asyncio.run(run_metrics(app))
        st.sidebar.write(stats)