import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from agent import create_app, graph, clean_json
#from graph import build_graph

# --- FastAPI app ---
server = FastAPI(title="Credit Risk Agent API")


class CreditRequest(BaseModel):
    user_id: int


# --- Lifespan (modern way) ---
@server.on_event("startup")
async def startup():
    #graph = build_graph()
    server.state.app = await create_app(graph)


# --- Endpoint ---
@server.post("/assess")
async def assess_credit(request: CreditRequest):
    try:
        app = server.state.app
        config = {
            "configurable": {
                "thread_id": f"{request.user_id}_{uuid.uuid4()}"
            }
        }

        result = await app.ainvoke(
            {"user_id": request.user_id},
            config=config
        )

        from agent import clean_json
        return clean_json(result)

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(server, host="0.0.0.0", port=8000)