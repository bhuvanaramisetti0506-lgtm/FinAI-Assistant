from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from google import genai
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔑 PASTE YOUR NEW GEMINI API KEY HERE
client = genai.Client(api_key="PASTE_YOUR_GEMINI_KEY_HERE")

# --- DATABASE IN-MEMORY ---
mock_transactions = [
    {"date": "2026-05-15", "description": "Starbucks Coffee", "category": "Food & Dining", "amount": 6.50},
    {"date": "2026-05-16", "description": "Whole Foods Grocery", "category": "Food & Dining", "amount": 145.00},
    {"date": "2026-05-17", "description": "Netflix Subscription", "category": "Entertainment", "amount": 15.49},
    {"date": "2026-05-18", "description": "Gas Station filling", "category": "Transportation", "amount": 45.00},
    {"date": "2026-05-19", "description": "Chipotle Mexican Grill", "category": "Food & Dining", "amount": 14.20},
]

mock_budgets = {
    "Food & Dining": 150.00,
    "Entertainment": 30.00,
    "Transportation": 100.00
}

class ChatMessage(BaseModel):
    message: str

class Transaction(BaseModel):
    description: str
    category: str
    amount: float
    date: str

@app.get("/", response_class=HTMLResponse)
def read_index():
    with open("index.html", "r") as f:
        return f.read()

@app.get("/api/data")
def get_financial_data():
    return {"transactions": mock_transactions, "budgets": mock_budgets}

@app.post("/api/transaction")
def add_transaction(item: Transaction):
    new_tx = item.dict()
    mock_transactions.append(new_tx)
    return {"status": "success", "data": new_tx}

@app.post("/api/chat")
def chat_with_assistant(data: ChatMessage):
    user_query = data.message
    
    tx_history = "\n".join([f"- {t['date']}: {t['description']} ({t['category']}) -> ${t['amount']}" for t in mock_transactions])
    budget_rules = "\n".join([f"- {cat}: Budget ${amt}" for cat, amt in mock_budgets.items()])
    
    system_instruction = f"""
    You are an expert Virtual Personal Finance Assistant. 
    You have access to the user's financial profile listed below. 
    Answer questions accurately using this data, keeping responses concise (2-4 sentences). 
    If they are over budget, politely warn them.
    
    USER BUDGETS:
    {budget_rules}
    
    USER TRANSACTION HISTORY:
    {tx_history}
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"{system_instruction}\n\nUser Question: {user_query}"
        )
        return {"reply": response.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))