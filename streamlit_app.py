import streamlit as st
import time
from transcript import get_trasncript, get_video_title, split_transcript
from summary import summarize_transcript
from googleDocs_oauth import create_document  # Using OAuth2 version
from chatbot import get_answer  # Import chatbot functionality
import os
from datetime import datetime
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
import io

# Configure page
st.set_page_config(
    page_title="YouTube Video Summarizer",
    page_icon="📺",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        color: #1f77b4;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
        color: #155724;
        font-weight: 500;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .chat-container {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
        max-height: 400px;
        overflow-y: auto;
    }
    .user-message {
        background-color: #007bff;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 1rem 1rem 0.25rem 1rem;
        margin: 0.5rem 0;
        margin-left: 20%;
        text-align: right;
    }
    .bot-message {
        background-color: #e9ecef;
        color: #333;
        padding: 0.5rem 1rem;
        border-radius: 1rem 1rem 1rem 0.25rem;
        margin: 0.5rem 0;
        margin-right: 20%;
        text-align: left;
    }
    .chat-input {
        margin-top: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<h1 class="main-header">📺 YouTube Video Summarizer</h1>', unsafe_allow_html=True)

# Sidebar for additional info
with st.sidebar:
    st.markdown("### ℹ️ How it works:")
    st.markdown("""
    1. **Paste YouTube URLs** - Enter multiple YouTube video URLs (one per line)
    2. **Fetch Transcripts** - Extract transcripts for all videos automatically
    3. **Generate Summaries** - AI-powered summarization using Llama 3.1 for each video
    4. **Create Documents** - Save each summary to Google Docs (optional)
    5. **Download** - Get summaries as DOCX or TXT files for each video
    6. **Chat with Content** - Select any video and ask questions using AI chatbot
    """)
    
    st.markdown("### 🔧 Requirements:")
    st.markdown("""
    - Valid YouTube videos with transcripts
    - Google Docs API OAuth2 credentials (`credentials.json`)
    - Hugging Face API access
    - Google Gemini API key for chatbot functionality
    - Vector database with video content (auto-generated for each video)
    """)
    
    # Google Docs Setup Instructions
    with st.expander("📋 Google Docs Setup Instructions"):
        st.markdown("""
        **To enable Google Docs integration:**
        
        1. **Go to Google Cloud Console:**
           - Visit: https://console.cloud.google.com/
           - Select your project: `lang-476107`
        
        2. **Enable Google Docs API:**
           - Go to "APIs & Services" → "Library"
           - Search for "Google Docs API" and enable it
        
        3. **Create OAuth2 Credentials:**
           - Go to "APIs & Services" → "Credentials"
           - Click "Create Credentials" → "OAuth client ID"
           - Choose "Desktop application"
           - Download the JSON file as `credentials.json`
           - Place it in your project folder
        
        4. **First Run:**
           - The app will open a browser window for authentication
           - Sign in with your Google account
           - Grant permissions for Google Docs access
        """)
    
    # Debug section for Google Docs
    if st.checkbox("🔍 Debug Google Docs Connection"):
        st.markdown("#### Testing Google Docs API...")
        try:
            from googleDocs_oauth import get_docs_service
            service = get_docs_service()
            if service:
                st.success("✅ Google Docs API connection successful!")
            else:
                st.error("❌ Google Docs API connection failed!")
                st.info("Make sure 'credentials.json' is in the project folder.")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

# Main content area
col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("### 📝 Enter YouTube Video URLs")
    
    # URL input - now supporting multiple URLs
    urls_input = st.text_area(
        "YouTube URLs (one per line)",
        placeholder="https://www.youtube.com/watch?v=...\nhttps://www.youtube.com/watch?v=...\nhttps://www.youtube.com/watch?v=...",
        help="Paste YouTube video URLs here, one URL per line. You can add multiple videos to process them all at once.",
        height=120
    )
    
    # Submit button
    submit_button = st.button("🚀 Generate Summaries for All Videos", type="primary", use_container_width=True)

# Function to create DOCX document
def create_docx_file(title, summary, transcript):
    """Create a formatted DOCX document with title, summary, and transcript."""
    doc = Document()
    
    # Add title
    title_paragraph = doc.add_heading(title, 0)
    title_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add subtitle with date
    subtitle = doc.add_paragraph(f"YouTube Video Analysis")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.runs[0].italic = True
    
    # Add date
    date_paragraph = doc.add_paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
    date_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_paragraph.runs[0].font.size = Inches(0.1)
    
    # Add page break
    doc.add_page_break()
    
    # Add summary section
    doc.add_heading('📋 Executive Summary', level=1)
    summary_paragraph = doc.add_paragraph(summary)
    summary_paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    # Add spacing
    doc.add_paragraph()
    
    # Add transcript section
    doc.add_heading('📝 Full Transcript', level=1)
    transcript_paragraph = doc.add_paragraph(transcript)
    transcript_paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    # Add footer
    doc.add_paragraph()
    footer = doc.add_paragraph("Generated by YouTube Video Summarizer")
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.runs[0].font.size = Inches(0.1)
    footer.runs[0].italic = True
    
    # Save to bytes
    doc_bytes = io.BytesIO()
    doc.save(doc_bytes)
    doc_bytes.seek(0)
    
    return doc_bytes.getvalue()

# Initialize session state for multiple videos
if 'videos_processed' not in st.session_state:
    st.session_state.videos_processed = []
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'chatbot_available' not in st.session_state:
    st.session_state.chatbot_available = False
if 'selected_video_index' not in st.session_state:
    st.session_state.selected_video_index = 0

# Process when submit button is clicked
if submit_button and urls_input:
    urls = [url.strip() for url in urls_input.strip().split('\n') if url.strip()]
    
    if not urls:
        st.error("Please enter at least one valid YouTube URL")
    else:
        # Reset session state
        st.session_state.videos_processed = []
        st.session_state.chat_history = []
        st.session_state.chatbot_available = False
        st.session_state.selected_video_index = 0
        
        # Clear vector database to avoid mixing with previous videos
        from chatbot import clear_vector_store, test_vector_store
        status_text = st.empty()
        status_text.text("🗑️ Clearing previous video data from database...")
        
        try:
            clear_vector_store()
            # Test if vector store is working
            if not test_vector_store():
                st.error("❌ Vector database initialization failed. Please refresh the page and try again.")
                st.stop()
        except Exception as e:
            st.error(f"❌ Error initializing vector database: {str(e)}")
            st.info("💡 Try refreshing the page. If the problem persists, check if the chroma_langchain_db directory is accessible.")
            st.stop()
        
        # Create progress containers
        overall_progress = st.progress(0)
        
        # Process each URL
        for i, url in enumerate(urls):
            try:
                st.markdown(f"### Processing Video {i+1}/{len(urls)}")
                video_progress = st.progress(0)
                
                # Step 1: Fetch transcript
                status_text.text(f"🔄 Video {i+1}: Fetching transcript...")
                video_progress.progress(10)
                
                transcript = get_trasncript(url)
                if len(transcript) == 0:
                    st.error(f"❌ No transcript found for video {i+1}. Skipping...")
                    continue
                
                # Step 2: Get video title
                status_text.text(f"🔄 Video {i+1}: Fetching video title...")
                video_progress.progress(30)
                
                video_title = get_video_title(url)
                
                # Step 3: Split transcript with video metadata
                status_text.text(f"🔄 Video {i+1}: Splitting transcript into chunks...")
                video_progress.progress(50)
                
                chunks = split_transcript(transcript, video_title, url)
                
                # Step 4: Generate summary
                status_text.text(f"🔄 Video {i+1}: Generating AI summary...")
                video_progress.progress(70)
                
                summary = summarize_transcript(chunks)
                
                # Step 5: Create Google Docs document (optional)
                status_text.text(f"🔄 Video {i+1}: Creating Google Docs document...")
                video_progress.progress(90)
                
                document_url = ""
                try:
                    document_url = create_document(video_title, transcript, summary)
                except Exception as e:
                    st.warning(f"⚠️ Could not create Google Docs for video {i+1}: {str(e)}")
                
                # Store video data
                video_data = {
                    'url': url,
                    'title': video_title,
                    'transcript': transcript,
                    'summary': summary,
                    'document_url': document_url
                }
                st.session_state.videos_processed.append(video_data)
                
                video_progress.progress(100)
                st.success(f"✅ Video {i+1} processed successfully!")
                
                # Update overall progress
                overall_progress.progress((i + 1) / len(urls))
                
            except Exception as e:
                st.error(f"❌ Error processing video {i+1}: {str(e)}")
        
        if st.session_state.videos_processed:
            st.session_state.chatbot_available = True
            status_text.text(f"✅ Successfully processed {len(st.session_state.videos_processed)} out of {len(urls)} videos!")
        
        # Clear progress indicators after a moment
        time.sleep(2)
        overall_progress.empty()
        status_text.empty()

# Display results if videos are processed
if st.session_state.videos_processed:
    st.markdown("---")
    
    # Success message
    st.markdown(f'<div class="success-box"><strong>✅ Successfully processed {len(st.session_state.videos_processed)} video(s)!</strong></div>', unsafe_allow_html=True)
    
    # Display each video's information
    for i, video_data in enumerate(st.session_state.videos_processed):
        st.markdown(f"## 📺 Video {i+1}: {video_data['title']}")
        
        # Video information
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**🔗 URL:** {video_data['url']}")
        with col2:
            st.markdown(f"**📄 Transcript Length:** {len(video_data['transcript'])} characters")
        
        # Summary section
        st.markdown("### 📋 Generated Summary")
        st.markdown(video_data['summary'])
        
        # Google Docs and download section
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("#### 📥 Download Options")
            
            # Create DOCX file for this video
            docx_content = create_docx_file(
                video_data['title'],
                video_data['summary'],
                video_data['transcript']
            )
            
            docx_filename = f"youtube_summary_video{i+1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
            
            # Download DOCX button
            st.download_button(
                label=f"📄 Download DOCX for Video {i+1}",
                data=docx_content,
                file_name=docx_filename,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True,
                help="Download the complete analysis as a formatted Word document",
                key=f"docx_{i}"
            )
            
            # TXT option as fallback
            txt_content = f"Video Title: {video_data['title']}\n\n"
            txt_content += f"Summary:\n{video_data['summary']}\n\n"
            txt_content += f"Full Transcript:\n{video_data['transcript']}"
            
            txt_filename = f"youtube_summary_video{i+1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            st.download_button(
                label=f"📝 Download TXT for Video {i+1}",
                data=txt_content,
                file_name=txt_filename,
                mime="text/plain",
                use_container_width=True,
                help="Download as plain text file",
                key=f"txt_{i}"
            )
        
        with col2:
            # Google Docs section
            if video_data['document_url']:
                st.markdown("#### 🔗 Google Docs")
                st.markdown(f"[**Open Video {i+1} in Google Docs**]({video_data['document_url']})")
                st.success("✅ Google Docs created!")
            else:
                st.markdown("#### ⚠️ Google Docs")
                st.warning("Could not create Google Docs")
        
        # Additional information for this video
        with st.expander(f"📊 Video {i+1} Statistics"):
            st.metric("Summary Length", f"{len(video_data['summary'])} characters")
            st.metric("Transcript Length", f"{len(video_data['transcript'])} characters")
            st.metric("Compression Ratio", f"{len(video_data['summary'])/len(video_data['transcript'])*100:.1f}%")
        
        with st.expander(f"📝 Full Transcript for Video {i+1}"):
            st.text_area(f"Complete Transcript - Video {i+1}", video_data['transcript'], height=300, key=f"transcript_{i}")
        
        if i < len(st.session_state.videos_processed) - 1:
            st.markdown("---")
    
    # Chatbot Section
    if st.session_state.chatbot_available:
        st.markdown("---")
        st.markdown("### 🤖 Chat with Video Content")
        st.markdown('<div class="success-box">💬 Ask questions about your processed videos! Select a video below and the chatbot will use its transcript and summary to answer your queries.</div>', unsafe_allow_html=True)
        
        # Video selection for chatbot
        if len(st.session_state.videos_processed) > 1:
            st.markdown("#### 🎬 Select Video to Chat About:")
            video_options = [f"Video {i+1}: {video['title']}" for i, video in enumerate(st.session_state.videos_processed)]
            selected_video_option = st.selectbox(
                "Choose which video you want to discuss:",
                options=video_options,
                index=st.session_state.selected_video_index,
                help="Select the video you want to ask questions about"
            )
            # Update selected video index
            st.session_state.selected_video_index = video_options.index(selected_video_option)
        else:
            st.session_state.selected_video_index = 0
        
        # Get selected video data
        selected_video = st.session_state.videos_processed[st.session_state.selected_video_index]
        
        # Display current video info
        st.info(f"🎬 Currently chatting about: **{selected_video['title']}**")
        
        # Chat interface
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        
        # Display chat history
        for message in st.session_state.chat_history:
            if message["role"] == "user":
                st.markdown(f'<div class="user-message"><strong>You:</strong> {message["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="bot-message"><strong>🤖 Bot:</strong> {message["content"]}</div>', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Chat input
        col1, col2 = st.columns([4, 1])
        with col1:
            user_question = st.text_input(
                f"Ask a question about {selected_video['title']}:",
                placeholder="e.g., What are the main points discussed?",
                key=f"chat_input_{len(st.session_state.chat_history)}",
                help="Ask questions about the selected video's content, summary, or transcript"
            )
        with col2:
            send_button = st.button("Send", type="primary", use_container_width=True, key=f"send_btn_{len(st.session_state.chat_history)}")
        
        # Process chat input
        if send_button and user_question.strip():
            try:
                # Add user message to chat history
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": user_question
                })
                
                # Get bot response using selected video's title
                with st.spinner("🤖 Thinking..."):
                    bot_response = get_answer(user_question, selected_video['title'])
                
                # Add bot response to chat history
                st.session_state.chat_history.append({
                    "role": "bot",
                    "content": bot_response
                })
                
                # Rerun to show the new messages
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Error getting response: {str(e)}")
                st.info("💡 Make sure the vector database is properly set up and contains the video content.")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat History", help="Clear all chat messages"):
            st.session_state.chat_history = []
            st.rerun()
        
        # Debug information (can be removed in production)
        with st.expander("🔍 Debug Information"):
            st.write(f"Chat history length: {len(st.session_state.chat_history)}")
            st.write(f"Selected video index: {st.session_state.selected_video_index}")
            st.write(f"Total videos processed: {len(st.session_state.videos_processed)}")
            
            # Show videos stored in vector database
            try:
                from chatbot import get_stored_video_titles
                stored_titles = get_stored_video_titles()
                st.write(f"Videos in database: {len(stored_titles)}")
                for title in stored_titles:
                    st.write(f"- {title}")
            except Exception as e:
                st.write(f"Error getting stored videos: {e}")
            
            st.write("Recent messages:")
            for i, msg in enumerate(st.session_state.chat_history[-3:]):
                st.write(f"{i+1}. {msg['role']}: {msg['content'][:100]}...")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666;'>"
    "Built with ❤️ using Streamlit, LangChain, and Hugging Face"
    "</div>",
    unsafe_allow_html=True
)
