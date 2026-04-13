import os
import argparse
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# -----------------------------------------------------------------------------
# Configuration & Constants
# -----------------------------------------------------------------------------
CHROMA_PATH = "./chroma_db"
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"

# Performance Considerations:
# 1000 chunk size with 200 overlap strikes a good balance for extracting 
# meaningful semantic paragraphs while keeping adjacent context.
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200

def get_embeddings():
    """Return the embedding model. Ensure OPENAI_API_KEY is set."""
    if not os.environ.get("OPENAI_API_KEY"):
        raise ValueError("\nERROR: OPENAI_API_KEY environment variable not set. Please set it before running.")
    return OpenAIEmbeddings(model=EMBEDDING_MODEL)

# -----------------------------------------------------------------------------
# Indexing Pipeline
# -----------------------------------------------------------------------------
def index_pdf(pdf_path: str):
    """Load a PDF, extract text, split it into chunks, embed, and store in ChromaDB."""
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at {pdf_path}")

    # 1. Load PDF and Extract Text
    print(f"Loading PDF from {pdf_path}...")
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()
    print(f"Loaded {len(documents)} pages.")
    
    # 2. Chunking: Split text into overlapping segments
    print("Splitting text into chunks...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        add_start_index=True 
    )
    chunks = text_splitter.split_documents(documents)
    print(f"Generated {len(chunks)} chunks.")
    
    # 3 & 4. Embeddings & Vector Store: Compute embeddings and store locally
    print("Generating embeddings and indexing into ChromaDB (this may take a moment)...")
    db = Chroma.from_documents(
        chunks, 
        get_embeddings(), 
        persist_directory=CHROMA_PATH
    )
    print(f"Successfully indexed system. Vector store persisted to '{CHROMA_PATH}' directory.")

# -----------------------------------------------------------------------------
# Query Pipeline
# -----------------------------------------------------------------------------
def format_docs(docs):
    """Format matching documents to include source context for explicit citations."""
    formatted_docs = []
    for doc in docs:
        source = doc.metadata.get('source', 'Unknown source')
        page = doc.metadata.get('page', 'Unknown page')
        # Instructing the LLM precisely where this chunk came from
        formatted_docs.append(f"[Source: {source}, Page: {page}]\n{doc.page_content}")
    return "\n\n".join(formatted_docs)

def query_system(question: str):
    """Query ChromaDB and utilize an LLM to formulate a grounded answer."""
    print("Initializing ChromaDB connection...")
    db = Chroma(persist_directory=CHROMA_PATH, embedding_function=get_embeddings())
    
    # 1. Retrieval Setup: Fetch top 5 most relevant semantic chunks
    retriever = db.as_retriever(search_kwargs={"k": 5})
    
    # 2. Strict RAG Prompt to enforce grounding and prevent hallucinations
    prompt_template = """
    You are a precise technical support engineer. Your task is to accurately answer the user's question based ONLY on the provided document context below.
    
    Rules for Answering:
    1. Grounding: Only use facts explicitly mentioned in the context. Do NOT use outside knowledge.
    2. Hallucination Prevention: If the context does not contain the answer, reply EXACTLY with: "I could not find the answer in the provided document." 
    3. Citation: When providing an answer, append the citation referencing the Source and Page number provided in the context tags.

    Context:
    {context}
    
    Question: {question}
    
    Answer:
    """
    
    prompt = PromptTemplate.from_template(prompt_template)
    
    # Temperature 0.0 minimizes randomness and favors factuality
    llm = ChatOpenAI(model=LLM_MODEL, temperature=0.0)
    
    # 3. LangChain Expression Language (LCEL) Pipeline
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    print(f"\nEvaluating Query: '{question}'\n")
    response = rag_chain.invoke(question)
    
    print("=" * 60)
    print("✨ RESPONSE:")
    print("-" * 60)
    print(response)
    print("=" * 60)

# -----------------------------------------------------------------------------
# CLI Entry Point
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Minimal RAG Pipeline using PDF, ChromaDB, and LangChain")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # Index Subparser
    index_parser = subparsers.add_parser("index", help="Index a PDF file into ChromaDB")
    index_parser.add_argument("pdf_path", type=str, help="Path to the PDF file")
    
    # Query Subparser
    query_parser = subparsers.add_parser("query", help="Query the indexed documents")
    query_parser.add_argument("question", type=str, help="The question to ask")
    
    args = parser.parse_args()
    
    try:
        if args.command == "index":
            index_pdf(args.pdf_path)
        elif args.command == "query":
            query_system(args.question)
    except Exception as e:
        print(f"{e}")
