"""
Google Docs OAuth2 Setup Helper

This script helps you set up OAuth2 credentials for Google Docs API.
Run this script to test your Google Docs connection.
"""

import os
from googleDocs_oauth import get_docs_service

def test_google_docs_connection():
    print("🔍 Testing Google Docs API connection...")
    print("=" * 50)
    
    # Check if credentials file exists
    if not os.path.exists('credentials.json'):
        print("❌ Error: 'credentials.json' not found!")
        print("\n📋 To fix this:")
        print("1. Go to Google Cloud Console: https://console.cloud.google.com/")
        print("2. Select your project: lang-476107")
        print("3. Go to 'APIs & Services' → 'Library'")
        print("4. Search for 'Google Docs API' and enable it")
        print("5. Go to 'APIs & Services' → 'Credentials'")
        print("6. Click 'Create Credentials' → 'OAuth client ID'")
        print("7. Choose 'Desktop application'")
        print("8. Download the JSON file as 'credentials.json'")
        print("9. Place it in this project folder")
        return False
    
    print("✅ Found credentials.json file")
    
    # Test connection
    try:
        service = get_docs_service()
        if service:
            print("✅ Google Docs API connection successful!")
            print("🎉 You can now use Google Docs integration in the Streamlit app!")
            return True
        else:
            print("❌ Google Docs API connection failed!")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    test_google_docs_connection()
