from pydantic import BaseModel, Field


class workFlowState(BaseModel):
    rag_check: bool = Field(default=False)
    user_query: str
    classification_and_tool_response:list= Field(default={}, description="It will contain the classification of the query and tool calls ")
    rag_docs:list=Field(default=[],description="it will contain the relavent documents from vectorstore")
    medical_response:str=Field(default="User did not request for Medical Query")
    rag_response:str=Field(default="User did not request RAG information.")
