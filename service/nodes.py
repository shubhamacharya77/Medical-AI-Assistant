from service.state import workFlowState
from fastapi import HTTPException,status
from service.models import chat_model
from service.prompt import classification_prompt,rag_Prompt,response_Prompt
from service.tools import tool_list
from service.vector import search_Doc
from dotenv import load_dotenv
load_dotenv()
#rag flow
#router method
def rag_check_route(state:workFlowState):
    """this node will confirm that we have to go with RAG or api methods"""
    try: 
        if state.rag_check is False:
            return "medical_query"
        elif state.rag_check is True:
            return "rag"
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail={"error":str(e)})

def rag_query(state:workFlowState):
    """this node will search relvent document form the vectore store"""
    try:
        docs=search_Doc(state.user_query)
        return{
            "rag_docs":docs
        }
    except Exception as e :
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail={"error":str(e)})

def classification(state:workFlowState):
    try:
        prompt=classification_prompt(state.user_query)
        model_with_tool=chat_model.bind_tools(tool_list)
        response=model_with_tool.invoke(prompt)
        tool_map = {tool.name: tool for tool in tool_list}
        result=[]
        if response.tool_calls:
            for tool_call in response.tool_calls:
                tool_name = tool_call["name"]
                tool_result= tool_map[tool_name].invoke(
                    tool_call["args"]
                )

                result.append({
                    "tool_name":tool_name,
                    "tool_result":tool_result
                })
        return {
            "classification_and_tool_response":result
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)

def response_node(state:workFlowState):
    try:
        if state.rag_check is False:
            medical_response=response_Prompt(state.user_query,state.classification_and_tool_response)
            response=chat_model.invoke(medical_response)
            return{
            "medical_response":response.content
        }
        else: 
            rag_response=rag_Prompt(state.user_query,state.rag_docs)
            response=chat_model.invoke(rag_response)
            return{
                "rag_response":response.content
            }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail={"error":str(e)})
    
    