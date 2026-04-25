## AI Credit Risk Assessment System

An intelligent credit risk assessment platform that uses LangGraph agents and Model Context Protocol (MCP) to provide comprehensive credit risk analysis and lending decisions.

## 📋 Overview

This system evaluates credit applications by analyzing user financial profiles, risk metrics, eligibility criteria, and scenario-based stress testing. It uses an agentic workflow powered by LangGraph to orchestrate multiple analysis tasks and deliver intelligent credit decisions with LLM-generated explanations.

## ✨ Features

- **User Profile Analysis**: Retrieve and analyze customer financial profiles
- **Risk Metrics Computation**: Calculate DTI ratios, credit inquiry trends, and risk scores
- **Eligibility Checking**: Multi-factor eligibility assessment based on lending criteria
- **Scenario Analysis**: Stress test credit profiles against financial shocks (e.g., income drops)
- **Product Recommendations**: Suggest eligible credit products based on profile
- **Intelligent Decision Making**: LLM-powered reasoning with human-readable explanations
- **Real-time Dashboard**: Streamlit UI for instant credit risk assessment
- **REST API**: FastAPI backend for programmatic access

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│     Streamlit Web UI (UI.py)        │
└──────────────┬──────────────────────┘
               │ HTTP Request
┌──────────────▼──────────────────────┐
│    FastAPI Server (api.py)          │
└──────────────┬──────────────────────┘
               │ Graph Invocation
┌──────────────▼──────────────────────┐
│  LangGraph Agent (agent.py)         │
│  - Profile Node                     │
│  - Risk Analysis Node               │
│  - Eligibility Node                 │
│  - Scenario Node                    │
│  - Product Node                     │
│  - Decision Node                    │
└──────────────┬──────────────────────┘
               │ MCP Tool Calls
┌──────────────▼──────────────────────┐
│  MCP Server (mcp_server.py)         │
│  - get_user_profile                 │
│  - compute_risk_metrics             │
│  - check_eligibility                │
│  - simulate_scenario                │
│  - get_eligible_products            │
└──────────────┬──────────────────────┘
               │ Data Access
┌──────────────▼──────────────────────┐
│   Financial Dataset (CSV)           │
│   200K+ User Records                │
└─────────────────────────────────────┘
```

## 🛠️ Tech Stack

- **Backend Framework**: FastAPI
- **Workflow Orchestration**: LangGraph
- **LLM Integration**: LangChain with Ollama
- **MCP Protocol**: Model Context Protocol for tool integration
- **Frontend**: Streamlit
- **Data Processing**: Pandas
- **Containerization**: Docker
- **HTTP Client**: Requests

## 📦 Installation

### Prerequisites
- Python 3.9+
- pip or conda
- Ollama (for local LLM inference)

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd MCP_practice
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Ensure data directory exists**
```bash
mkdir -p data
# Add your financial_dataset.csv to the data directory
```

## 🚀 Usage

### Option 1: Full Stack (Recommended)

Run all services simultaneously:

```bash
# Terminal 1: Start MCP Server
python mcp_server.py

# Terminal 2: Start FastAPI Server
python api.py

# Terminal 3: Start Streamlit Dashboard
streamlit run UI.py
```

Then open `http://localhost:8501` in your browser and enter a user ID to get a credit assessment.

### Option 2: Docker

```bash
docker build -t credit-risk-system .
docker run -p 8001:8001 -p 8501:8501 credit-risk-system
```

### Option 3: API Only

Use the FastAPI REST endpoint directly:

```bash
python api.py
```

Then make requests:
```bash
curl -X POST http://localhost:8001/assess \
  -H "Content-Type: application/json" \
  -d '{"user_id": 123}'
```

## 🔌 API Endpoints

### POST `/assess`
Assess credit risk for a user.

**Request:**
```json
{
  "user_id": 123
}
```

**Response:**
```json
{
  "status": "APPROVED|REJECTED|CAUTION",
  "reason": "Approval/Rejection reason or list of reasons",
  "scenario_impact": {...},
  "eligible_products": [...],
  "llm_explanation": "AI Officer's summary and reasoning"
}
```

## 📂 File Structure

```
.
├── api.py                    # FastAPI server
├── agent.py                  # LangGraph workflow definition
├── mcp_server.py             # MCP tools & data layer
├── mcp_client.py             # MCP client for agent
├── UI.py                     # Streamlit dashboard
├── data_generation.ipynb     # Synthetic data generation
├── requirements.txt          # Python dependencies
├── Dockerfile                # Container configuration
├── LICENSE                   # Project license
├── data/                     # Financial dataset directory
└── README.md                 # This file
```

## 🔧 Configuration

### Key Parameters (editable in source files):

**api.py:**
- `host`: 0.0.0.0
- `port`: 8001

**UI.py:**
- `API_URL`: http://localhost:8001
- `max_user_id`: 200000

**mcp_server.py:**
- `data/final_financial_dataset_200k.csv`: Path to financial data

## 📊 How It Works

1. **User Request**: User enters ID in Streamlit UI
2. **API Call**: Dashboard sends HTTP POST to `/assess`
3. **Graph Execution**: FastAPI invokes LangGraph agent
4. **Parallel Analysis**: 5 MCP tools run in parallel:
   - Profile retrieval
   - Risk calculation
   - Eligibility check
   - Scenario simulation
   - Product recommendation
5. **Decision Logic**: Decision node synthesizes results
6. **LLM Explanation**: Ollama generates natural language summary
7. **Response**: User sees approval status, reasons, and AI explanation

## 🎯 Decision Logic

- **REJECTED**: User fails eligibility checks (low income, poor credit score, high DTI, etc.)
- **CAUTION**: User is eligible but flagged as high-risk
- **APPROVED**: User passes all criteria with favorable risk profile

## 🤝 Contributing

Contributions welcome! Please feel free to submit issues or pull requests.

## 📄 License

See LICENSE file for details.

## 📞 Support

For issues or questions, please open an issue on the repository.