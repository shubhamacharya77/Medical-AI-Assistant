from fastapi import APIRouter,status,HTTPException
from pydantic import BaseModel
from service.graph import workflow
router=APIRouter()

class schema(BaseModel):
    user_query:str
    rag_check:bool
@router.post("/chat")
def chat(request:schema):
    try:
        response=workflow.invoke({
            "user_query":request.user_query,
            "rag_check":request.rag_check 
        })
        return{
            "message":response
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail={"error":str(e)})