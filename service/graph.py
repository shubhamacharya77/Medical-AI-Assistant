from langgraph.graph import StateGraph,START,END
from service.nodes import *
from service.state import workFlowState


graph=StateGraph(workFlowState)

graph.add_node("rag_query",rag_query)
graph.add_node("classification",classification)
graph.add_node("response_node",response_node)
# graph.add_node("context_check",context_check)

graph.add_conditional_edges(START,rag_check_route,{"medical_query":"classification","rag":"rag_query"})
graph.add_edge("rag_query","response_node")
graph.add_edge("classification","response_node")
graph.add_edge("response_node",END)
# graph.add_conditional_edges("context_check",context_check,{True:END,False:"classification"})


workflow=graph.compile()
