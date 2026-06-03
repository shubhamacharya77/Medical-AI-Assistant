from fastapi import FastAPI
from router.chat import router as chat
from router.document_upload import router as docs
from dotenv import load_dotenv

load_dotenv()
app=FastAPI()

app.include_router(chat)
app.include_router(docs)
@app.get("/")
def healthCheck():
    return {
        "message":"server is running !"
    }

