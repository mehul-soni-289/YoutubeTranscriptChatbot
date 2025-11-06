from langchain_community.document_loaders import YoutubeLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from yt_dlp import YoutubeDL
from chatbot import vector_store
from langchain_core.documents import Document

def get_trasncript(url) : 
    transcription = ""
    try : 
        loader = YoutubeLoader.from_youtube_url(
        url,
        add_video_info=False,
        language=["en"],
    )
        transcription=loader.load()[0].page_content
        return transcription
    except  : 
        print("No transcript found")
        return transcription

def get_video_title(url) : 
    ydl_opts = {
    'quiet': True,         
    'no_warnings': True,   
    'skip_download': True  
}
    with YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)
        return info['title']


def split_transcript(transcript, video_title="", video_url="")  : 
    splitter  = RecursiveCharacterTextSplitter(chunk_size=1500 , chunk_overlap=10)
    chunks = splitter.split_text(transcript)
    
    for i in chunks :
        # Add video metadata to each document chunk
        document = Document(
            page_content=i,
            metadata={
                "video_title": video_title,
                "video_url": video_url,
                "source": "youtube_transcript"
            }
        )
        
        try:
            vector_store.add_documents([document])
        except Exception as e:
            print(f"Error adding document to vector store: {e}")
            # Try to reinitialize the vector store and retry
            try:
                # Need to update the vector_store reference in the chatbot module
                import chatbot
                chatbot.vector_store = chatbot.initialize_vector_store()
                vector_store = chatbot.vector_store  # Update local reference
                vector_store.add_documents([document])
                print("Successfully added document after reinitializing vector store")
            except Exception as e2:
                print(f"Failed to add document even after reinitializing: {e2}")
                raise e2
    
    print(f'Document chunks for "{video_title}" inserted in vector store')
    return chunks



