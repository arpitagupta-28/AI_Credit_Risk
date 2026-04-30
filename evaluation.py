import ragas
from ragas.metrics import faithfulness, answer_relevancy
from ragas import evaluate
from langchain_ollama import ChatOllama
import pandas as pd

# Judge LLM
judge_llm = ChatOllama(model="phi3.5", base_url="http://localhost:11434")


async def get_all_checkpoint_ids(app):
    thread_ids = []
    async for state in app.checkpointer.alist(config=None):
        tid = state.config["configurable"]["thread_id"]
        if tid not in thread_ids:
            thread_ids.append(tid)
    return thread_ids


async def run_metrics(app):
    print("Fetching historical assessments...")

    user_ids = await get_all_checkpoint_ids(app)

    if not user_ids:
        print("No historical data found in checkpointer.")
        return

    print(f"Found {len(user_ids)} assessments: {user_ids}")

    eval_samples = []

    for tid in user_ids:
        config = {"configurable": {"thread_id": str(tid)}}
        state = await app.aget_state(config)

        if state.values:
            eval_samples.append({
                "question": "Assess credit risk for user",
                "contexts": [str(state.values.get("raw_data", ""))],
                "answer": state.values.get("summary", "")
            })

    if eval_samples:
        df = pd.DataFrame(eval_samples)

        result = evaluate(
            dataset=df,
            metrics=[faithfulness, answer_relevancy],
            llm=judge_llm
        )

        print("\n--- Evaluation Results ---")
        print(result)
    else:
        print("No valid states found.")