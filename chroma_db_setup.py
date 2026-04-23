import os
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document
from langchain_core.tools import tool

# Directory to persist Chroma DB locally
PERSIST_DIRECTORY = "./chroma_db"

def initialize_vectorstore():
    """Initializes and returns a Chroma VectorStore."""
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    vectorstore = Chroma(
        embedding_function=embeddings,
        persist_directory=PERSIST_DIRECTORY
    )
    return vectorstore

def add_documents_to_db(texts, metadatas=None):
    """
    Utility to add generic content to the database.
    Example usage:
        add_documents_to_db([
            "Santifer iRepair is open M-F from 10 to 14 and 17 to 21.",
            "Our location is Avenida Menéndez Pelayo 36"
        ])
    """
    vectorstore = initialize_vectorstore()
    
    docs = []
    for i, text in enumerate(texts):
        meta = metadatas[i] if metadatas else {"source": "local"}
        docs.append(Document(page_content=text, metadata=meta))
    
    vectorstore.add_documents(docs)
    print(f"Added {len(docs)} documents to DB.")

@tool
def search_store_knowledge(query: str) -> str:
    """Searches local documents for store policies, directions, specific repair nuances or warranties."""
    vectorstore = initialize_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    docs = retriever.invoke(query)
    return "\n\n".join([doc.page_content for doc in docs])

def get_knowledgedb_tool():
    """Returns a LangChain tool to query the Chroma vector store."""
    return search_store_knowledge

if __name__ == "__main__":
    # Example initialization if run directly
    sample_knowledge = [
        "Santifer iRepair is a specialized mobile, tablet and smartwatch repair shop in Seville.",
        "We are closed from August 18th to August 22nd due to public holidays. If picking up equipment, we ship via courier at no extra cost.",
        "Diagnostic appointments have a 19€ fee which is waived if the client accepts the repair.",
        "We offer premium screens for iPhones with 12 months warranty.",
    ]
    add_documents_to_db(sample_knowledge)
