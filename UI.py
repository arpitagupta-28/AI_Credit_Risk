import streamlit as st
import requests

st.set_page_config(page_title="Credit Risk Dashboard", layout="centered")

st.title("Your personal Credit Risk dashboard")

user_id = st.number_input("Enter your User ID", min_value=1, max_value=200000, step=1)

if st.button("Get Credit Risk Assessment"):
    with st.spinner("Fetching your credit risk assessment..."):
        try:
            response = requests.post("http://localhost:8001/assess", json={"user_id": user_id})
            if response.status_code == 200:
                data = response.json()
                
                status = data.get("status")
                if status == "APPROVED":
                    st.success(f"Status: {status}")
                elif status == "REJECTED":
                    st.error(f"Status: {status}")
                else:
                    st.warning(f"Status: {status}")
                
            # Show Reasons
                if data.get("reason"):
                    st.subheader("Key Findings")
                    reasons = data.get("reason", "No specific reasons provided")
                    if isinstance(reasons, list):
                        for reason in reasons:
                            st.write(f"- {reason}")
                    else:
                        st.write(f"- {reasons}")
                
                # Show the LLM Summary
                st.subheader("Officer's Summary")
                st.info(data.get("llm_explanation", "No summary available."))
                
            else:
                st.error("Error: Could not connect to the Risk API.")
        except Exception as e:
            st.error(f"Connection failed: {e}")