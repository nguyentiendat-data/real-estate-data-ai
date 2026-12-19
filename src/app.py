"""Local FastAPI service. Never bind this unauthenticated demo to a public address."""
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field
from src.config import ROOT,DB
from src.assistant import Retriever,ask

app=FastAPI(title="Housing Data Lab",version="1.0.0",description="Synthetic property data portfolio prototype")
retriever=Retriever()
class AskRequest(BaseModel):
    question:str=Field(min_length=3,max_length=400)
    use_llm:bool=False
@app.get("/",include_in_schema=False)
def dashboard():
    return FileResponse(ROOT/"dashboard/index.html",media_type="text/html")
@app.get("/api/health")
def health():
    return {"status":"ok","snapshot_available":DB.exists(),"synthetic":True}
@app.post("/api/ask")
def question(payload:AskRequest):
    return ask(payload.question,retriever,use_llm=payload.use_llm)

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=8000)
