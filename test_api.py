import requests
import base64
import os

# Configuration
API_URL = "http://localhost:8000/api/call-analytics"
API_KEY = "sk_track3_987654321"

def test_endpoint(audio_path, language="Tamil"):
    if not os.path.exists(audio_path):
        print(f"File not found: {audio_path}")
        return

    with open(audio_path, "rb") as f:
        audio_base64 = base64.b64encode(f.read()).decode()

    payload = {
        "language": language,
        "audioFormat": "mp3",
        "audioBase64": audio_base64
    }
    
    headers = {
        "x-api-key": API_KEY,
        "Content-Type": "application/json"
    }

    print(f"Sending request for {audio_path}...")
    response = requests.post(API_URL, json=payload, headers=headers)
    
    if response.status_code == 200:
        print("Success!")
        print(response.json())
    else:
        print(f"Error {response.status_code}: {response.text}")

if __name__ == "__main__":
    # Add a sample mp3 file named 'sample.mp3' to test
    test_endpoint("sample.mp3")
