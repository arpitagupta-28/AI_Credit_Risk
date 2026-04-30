from agent import app as agent_app

def export_data(user_id):
    config = {"configurable": {"thread_id": str(user_id)}}
    
    # This pulls the LAST saved state from the SQLite/Memory DB
    state = agent_app.get_state(config)
    
    # Now you have access to the raw data and the final summary for Eval
    raw_data = state.values.get("raw_data")
    summary = state.values.get("summary")
    
    return {"context": raw_data, "answer": summary}