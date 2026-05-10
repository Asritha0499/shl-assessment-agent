from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os
from knowledge_base import SHLCatalogKB
from agent import SHLAgent
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="SHL Assessment Advisor API")

# Initialize components
kb = SHLCatalogKB()
agent = SHLAgent(kb)

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

class Recommendation(BaseModel):
    name: str
    url: str
    test_type: str

class ChatResponse(BaseModel):
    reply: str
    recommendations: Optional[List[Recommendation]] = None
    end_of_conversation: bool = False

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        # Convert Pydantic models to dicts
        messages = [{"role": m.role, "content": m.content} for m in request.messages]
        
        # Get response from agent
        response_data = agent.get_response(messages)
        
        # Ensure schema compliance
        if "recommendations" in response_data and response_data["recommendations"] == []:
            response_data["recommendations"] = None
            
        return ChatResponse(**response_data)
    except Exception as e:
        print(f"Server Error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
