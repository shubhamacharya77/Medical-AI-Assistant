from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
load_dotenv()
import os

chat_model=ChatGroq(
    model=os.getenv("groq_chat_model"),
    api_key=os.getenv("GROQ_API_KEY")
)

embedding_model=HuggingFaceEmbeddings(
    model=os.getenv("huggingface_embedding_model")
)
