from fastapi import FastAPI, HTTPException
from agent import app
from pydantic import BaseModel
import uvicorn

server = FastAPI(title="Credit Risk Agent API")

class CreditRequest(BaseModel):
    user_id: int
        
@server.post("/assess")
async def assess_credit(request: CreditRequest):
    try:
        user_id = request.user_id
        result = await app.ainvoke({"user_id": request.user_id})
        return result
    except Exception as e:
        print(f"ERROR OCCURRED: {e}") # This will print in your terminal
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    
if __name__ == "__main__":
    uvicorn.run(server, host="0.0.0.0", port=8000)
    
    