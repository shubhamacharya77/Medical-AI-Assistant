from langchain_community.tools import tool
from service.state import workFlowState
from service.models import chat_model
from fastapi import HTTPException,status
from Bio import Entrez
from bs4 import BeautifulSoup
from tavily import TavilyClient
import wikipedia
import requests
import os 
@tool
def non_medical_query(request):
    """ Use when the query is unrelated to medicine."""
    try:
        response = chat_model.invoke(request)
        return {
            "non_medical_query": response.content
        }

    except Exception as e:
        return {
            "non_medical_query": str(e)
        }
    

@tool
def disease_info(request):
    """ Use when the query requests: Disease information, Symptoms, Causes, Diagnosis, Prognosis, Risk factors, Epidemiology, Treatment overview"""
    try:
        query =request

        summary = wikipedia.summary(query, sentences=5)

        return {
            "disease_info": summary
        }

    except Exception as e:
        return {
            "disease_info": f"Error: {str(e)}"
        }
    except Exception as e: 
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail={"error":str(e)})



@tool
def clinical_guideline(request: str):

    """
    Use ONLY when the user asks for:
    - WHO guidelines
    - NICE guidelines
    - ADA guidelines
    - official recommendations
    - treatment protocols
    """

    try:
        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

        query = (
            f"{request} clinical guideline "
            f"site:who.int OR site:nice.org.uk OR site:diabetesjournals.org"
        )

        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=3,
            include_answer=True,
            include_raw_content=False
        )

        results = response.get("results", [])

        guidelines = []

        for r in results:
            guidelines.append({
                "title": r.get("title"),
                "url": r.get("url"),
                "content": r.get("content", "")
            })
        result={
            "answer": response.get("answer", ""),
            "guidelines": guidelines
        }
        return { "clinical_guideline": result }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Clinical guideline search failed: {str(e)}"
        )
    


@tool
def drug_info(request):
    """Use when the query requests: Drug information, Medication details ,Side effects ,Drug interactions"""
    try:
        url = "https://api.fda.gov/drug/label.json"
        params = {
        "search":request,
        "limit": 1
        }
        data = requests.get(url, params=params).json()
        drug = data["results"][0]
        structured_output = {
            "brand_name": drug.get("openfda", {}).get("brand_name", []),
            "generic_name": drug.get("openfda", {}).get("generic_name", []),
            "manufacturer": drug.get("openfda", {}).get("manufacturer_name", []),
            "indications": drug.get("indications_and_usage", []),
            "warnings": drug.get("warnings", []),
            "dosage": drug.get("dosage_and_administration", [])
}
        return {
            "drug_info":structured_output
            }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail={"error":str(e)}) 

@tool
def paper_node(request: str):
    """Use ONLY when the user asks for:
    - research papers
    - scientific studies
    - clinical trials
    - systematic reviews
    - meta-analyses"""
    try:
        Entrez.email = "your_email@example.com"

        # Search PubMed
        search_handle = Entrez.esearch(
            db="pubmed",
            term=request,
            retmax=1
        )

        search_result = Entrez.read(search_handle)

        if not search_result["IdList"]:
            return {
                "paper": "No paper found."
            }

        pmid = search_result["IdList"][0]

        # Fetch PubMed article metadata + abstract
        fetch_handle = Entrez.efetch(
            db="pubmed",
            id=pmid,
            retmode="xml"
        )

        xml_data = fetch_handle.read()

        soup = BeautifulSoup(xml_data, "xml")

        article_title = soup.find("ArticleTitle")

        abstract_sections = soup.find_all("AbstractText")

        abstract = " ".join(
            section.get_text(" ", strip=True)
            for section in abstract_sections
        )

        paper={
            "pmid": pmid,
            "title": article_title.get_text(strip=True) if article_title else "No title found",
            "abstract": abstract if abstract else "No abstract available"
        }
        return{
            "paper":paper 
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e)}
        )
tool_list=[paper_node,drug_info,clinical_guideline,non_medical_query]