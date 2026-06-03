from langchain_community.vectorstores import Chroma
from service.models import embedding_model
from fastapi import HTTPException, status

db_path=f"Store"
vectoreDB=Chroma(
                collection_name="docs",
                embedding_function=embedding_model,
                persist_directory=db_path
        )
def store_Doc(docs):
        try: 
            vectoreDB.add_documents(docs)
            return {
                "message": "Documents added successfully"
            }

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": str(e)}
            )

def search_Doc( query: str):
        try:
                results = vectoreDB.similarity_search(
                query=query,
                k=3
            )
                return results

        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={"error": str(e)}
            )
