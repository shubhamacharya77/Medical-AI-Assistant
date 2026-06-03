from fastapi import APIRouter,status,HTTPException,File,UploadFile
from langchain_community.document_loaders import PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from service.vector import store_Doc
router=APIRouter()

@router.post("/document_upload")
async def doc_upload(file:UploadFile=File(...)):
    try:
        file_path=f"media/{file.filename}" 
        with open(file_path,"wb") as buffer:
            buffer.write(await file.read())
        loadder=PyMuPDFLoader(file_path)
        
        document=loadder.load()

        chunker=RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=100
        )
        chunks=chunker.split_documents(document)
        response=store_Doc(chunks)
        return response
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,detail={"error":str(e)})