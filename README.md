# YouTube Video Summarizer & RAG Chatbot - Streamlit UI

A modern web application that automatically summarizes YouTube videos using AI and provides an intelligent RAG (Retrieval Augmented Generation) chatbot to interact with video transcripts. Built with Streamlit, LangChain, Hugging Face, and Chroma vector database. Process multiple videos simultaneously and chat with their content!

## Features

- 🎥 **Multiple Video Processing**: Process multiple YouTube videos simultaneously (paste URLs one per line)
- 📝 **Automatic Transcript Extraction**: Fetches video transcripts automatically for all videos
- 🤖 **AI-Powered Summarization**: Uses Llama 3.1-8B-Instruct for intelligent summarization
- 💬 **RAG Chatbot**: Interactive AI chatbot powered by Retrieval Augmented Generation (RAG) to chat with video transcripts
- 🔍 **Vector Database**: Uses Chroma vector database with embeddings for intelligent content retrieval
- 📄 **Google Docs Integration**: Automatically creates formatted documents for each video
- 💾 **Download Options**: Download summary, transcript, or complete analysis for each video
- ⏳ **Real-time Progress**: Loading indicators for each processing step
- 📊 **Statistics**: Summary statistics and compression ratios
- 🎯 **Video-Specific Chat**: Select any processed video and ask questions about its content

## Installation

1. **Clone or download the project files**

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:

   Create a `.env` file in the project root with your API keys:

   ```
   HUGGINGFACE_API_TOKEN=your_huggingface_token_here
   GOOGLE_API_KEY=your_google_gemini_api_key_here (required for chatbot)
   GOOGLE_DOCS_API_KEY=your_google_docs_api_key_here (optional)
   ```

4. **Google Docs Setup** (Optional):
   - Download `credentials.json` from Google Cloud Console
   - Place it in the project root directory
   - The app will handle OAuth authentication automatically

## Running the Application

1. **Start the Streamlit app**:

   ```bash
   streamlit run streamlit_app.py
   ```

2. **Open your browser** and navigate to the URL shown in the terminal (usually `http://localhost:8501`)

3. **Use the application**:
   - Paste one or multiple YouTube video URLs (one per line)
   - Click "Generate Summary"
   - Wait for the AI to process all videos
   - Download summaries or view them in Google Docs
   - **Chat with transcripts**: After processing, use the RAG chatbot to ask questions about any video's content

## How It Works

### Video Processing Pipeline

1. **URL Input**: User pastes one or multiple YouTube video URLs (one per line)
2. **Transcript Fetching**: The app extracts video transcripts using LangChain's YouTubeLoader for all videos
3. **Text Processing**: Each transcript is split into manageable chunks with video metadata
4. **Vector Database Storage**: Transcript chunks are embedded and stored in Chroma vector database for RAG functionality
5. **AI Summarization**: Each chunk is summarized using Llama 3.1-8B-Instruct
6. **Final Summary**: Chunk summaries are combined into a coherent final summary for each video
7. **Document Creation**: Summary is saved to Google Docs (if configured) for each video
8. **Download Options**: User can download various formats for each processed video

### RAG Chatbot Functionality

1. **Vector Search**: When you ask a question, the chatbot searches the vector database for relevant transcript chunks
2. **Context Retrieval**: Retrieves the most relevant context from the selected video's transcript
3. **AI Response**: Uses Google Gemini 2.5 Flash to generate accurate answers based on the retrieved context
4. **Video-Specific Answers**: Can filter responses to specific videos, ensuring answers are relevant to the selected video
5. **Conversational Interface**: Maintains chat history for natural conversation flow

## File Structure

```
ProjectCopy/
├── streamlit_app.py          # Main Streamlit application
├── main.py                   # Original command-line version
├── transcript.py             # YouTube transcript extraction
├── summary.py                # AI summarization logic
├── googleDocs.py             # Google Docs integration
├── googleDocs_oauth.py       # Google OAuth authentication
├── chatbot.py                # RAG chatbot with vector database integration
├── demo.py                   # Demo script
├── test_google_docs.py       # Google Docs testing
├── requirements.txt          # Python dependencies
├── credentials.json          # Google API credentials (optional)
├── token.pickle             # Google OAuth token (auto-generated)
├── key.json                 # Additional keys (if needed)
├── .env                     # Environment variables
├── run_app.bat              # Windows batch script to run app
├── chroma_langchain_db/     # Chroma vector database (auto-generated)
└── vector_db/               # Additional vector database storage
```

## Requirements

- Python 3.8+
- Valid YouTube video(s) with available transcript(s)
- Hugging Face API token (for summarization)
- Google Gemini API key (for RAG chatbot functionality)
- Google Docs API credentials (optional, for document creation)

## Troubleshooting

### Common Issues

1. **"No transcript found"**:

   - Ensure the video has captions/transcript available
   - Try a different video

2. **Google Docs authentication errors**:

   - Delete `token.pickle` and re-authenticate
   - Ensure `credentials.json` is in the project root

3. **Hugging Face API errors**:

   - Verify your API token in the `.env` file
   - Check your Hugging Face account limits

4. **Streamlit not starting**:

   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility

5. **Chatbot not working**:
   - Verify `GOOGLE_API_KEY` is set in your `.env` file
   - Ensure videos have been processed successfully (vector database must contain video data)
   - Try clearing the vector database and reprocessing videos

## API Keys Setup

### Hugging Face (Required for Summarization)

1. Go to [Hugging Face Settings](https://huggingface.co/settings/tokens)
2. Create a new token
3. Add it to your `.env` file as `HUGGINGFACE_API_TOKEN`

### Google Gemini (Required for RAG Chatbot)

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file as `GOOGLE_API_KEY`
4. This enables the RAG chatbot functionality to answer questions about video transcripts

### Google Docs (Optional)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Google Docs API
3. Create credentials (OAuth 2.0)
4. Download `credentials.json` and place it in the project root

## License

This project is for educational and personal use. Please respect YouTube's terms of service and API rate limits.
