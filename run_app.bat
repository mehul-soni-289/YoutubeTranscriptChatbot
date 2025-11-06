@echo off
echo Starting YouTube Video Summarizer...
echo.
echo Make sure you have:
echo 1. Created a .env file with your HUGGINGFACE_API_TOKEN
echo 2. Placed credentials.json in this folder (for Google Docs)
echo.
echo Opening Streamlit app...
streamlit run streamlit_app.py
pause
