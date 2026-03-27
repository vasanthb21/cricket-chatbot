import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from nlp_engine import NLPEngine

app = FastAPI(title="Cricket Chatbot API")

# Enable CORS for the frontend Vite application
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the NLP Engine globally
kb_path = os.path.join(os.path.dirname(__file__), "data", "knowledge_base.json")
engine = NLPEngine(kb_path)

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    response: str

@app.post("/api/chat", response_model=QueryResponse)
async def chat(request: QueryRequest):
    answer = engine.get_response(request.query)
    return QueryResponse(response=answer)

@app.get("/api/health")
async def health():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
