from langchain_google_genai import GoogleGenerativeAIEmbeddings,ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain_chroma import Chroma 
load_dotenv()
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint


embedding = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")

def initialize_vector_store():
    """Initialize or reinitialize the vector store"""
    return Chroma(
        collection_name="example_collection",
        embedding_function=embedding,
        persist_directory="./chroma_langchain_db",
    )

# Initialize the vector store
vector_store = initialize_vector_store()

def test_vector_store():
    """Test if vector store is working properly"""
    try:
        # Try a simple operation to test the vector store
        vector_store.similarity_search("test", k=1)
        return True
    except Exception as e:
        print(f"Vector store test failed: {e}")
        return False

def clear_vector_store():
    """Clear all documents from the vector store and reinitialize it"""
    global vector_store
    try:
        # Delete the collection
        vector_store.delete_collection()
        print("Deleted existing collection")
        
        # Recreate the vector store
        vector_store = initialize_vector_store()
        print("Vector store cleared and reinitialized successfully")
    except Exception as e:
        print(f"Error clearing vector store: {e}")
        # If deletion fails, try to reinitialize anyway
        try:
            vector_store = initialize_vector_store()
            print("Vector store reinitialized after error")
        except Exception as e2:
            print(f"Failed to reinitialize vector store: {e2}")
        
def get_stored_video_titles():
    """Get list of video titles currently stored in vector database"""
    global vector_store  # Declare global at the beginning
    try:
        # Get all documents and extract unique video titles from metadata
        all_docs = vector_store.get()
        if 'metadatas' in all_docs and all_docs['metadatas']:
            titles = set()
            for metadata in all_docs['metadatas']:
                if metadata and 'video_title' in metadata:
                    titles.add(metadata['video_title'])
            return list(titles)
        return []
    except Exception as e:
        print(f"Error getting stored video titles: {e}")
        # If error, try to reinitialize the vector store
        try:
            vector_store = initialize_vector_store()
            print("Reinitialized vector store due to access error")
        except Exception as e2:
            print(f"Failed to reinitialize: {e2}")
        return []


def get_context(query, video_title="") : 
    global vector_store  # Declare global at the beginning
    try:
        if video_title:
            # Filter by specific video title using metadata
            answer = vector_store.similarity_search(
                query, 
                k=3,  # Get more results for better context
                filter={"video_title": video_title}
            )
            if not answer:  # Fallback if no results with filter
                print(f"No context found for video '{video_title}', searching all videos...")
                answer = vector_store.similarity_search(query, k=1)
        else:
            # Search all videos if no specific title provided
            answer = vector_store.similarity_search(query, k=1)
        return answer
    except Exception as e:
        print(f"Error in get_context: {e}")
        # Try to reinitialize and search again
        try:
            vector_store = initialize_vector_store()
            return vector_store.similarity_search(query, k=1)
        except Exception as e2:
            print(f"Failed to recover: {e2}")
            return []

def get_answer(query, title="") : 
    model = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
    )
    
    # Get context specifically from the selected video
    context_docs = get_context(query, title)
    
    if context_docs:
        # Combine multiple context chunks for better answers
        context = "\n\n".join([doc.page_content for doc in context_docs])
        video_source = f" (from video: '{title}')" if title else ""
    else:
        context = "No relevant context found."
        video_source = ""
    
    prompt = f"""You are an AI assistant helping users understand YouTube video content. 
    
    IMPORTANT: You are specifically answering about the video titled: "{title}"
    
    Context from this video{video_source}:
    {context}
    
    User Question: {query}
    
    Instructions:
    1. Answer based ONLY on the context from the specified video: "{title}"
    2. If the question is about the video title or what the video is about, use the title: "{title}"
    3. If the context doesn't contain relevant information, clearly state that the information is not available in this specific video
    4. Do not mix information from other videos
    5. Be specific that your answer relates to the video "{title}"
    
    Please provide a helpful and accurate answer:
    """
    
    response = model.invoke(prompt)
    return response.content

