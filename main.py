from transcript import get_trasncript , get_video_title , split_transcript 
from summary import summarize_transcript
from googleDocs import create_document


url = input("Enter Youtube Video URL : ") 

print("Fetching transcript...")

transcript = get_trasncript(url)
if(len(transcript) == 0) : 
    print("No transcript found Exiting...")
    exit(0)

print("Fetching video title...")

video_title = get_video_title(url)

print("Splitting transcript into chunks...")

chunks = split_transcript(transcript)

print("Generating summary...")

summary = summarize_transcript(chunks)

print(summary)

print("Writing to Google Docs...")

create_document(video_title , transcript , summary)