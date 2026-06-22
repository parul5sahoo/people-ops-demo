import google.auth
from google.auth.transport.requests import Request
import urllib.request
import urllib.error
import ssl
import os

def fetch_sheet():
    print("Obtaining Google Auth credentials...")
    try:
        credentials, _ = google.auth.default(
            scopes=["https://www.googleapis.com/auth/drive.readonly", "https://www.googleapis.com/auth/spreadsheets.readonly", "https://www.googleapis.com/auth/cloud-platform"]
        )
        if not credentials.valid:
            credentials.refresh(Request())
        token = credentials.token
        print("Successfully obtained token!")
    except Exception as e:
        print(f"Error obtaining credentials: {e}")
        return

    url = "https://docs.google.com/spreadsheets/d/1BEor0DsjyBPeuAup3HQ2poXHdYfxbPrwwPgwrcZabUo/export?format=csv&resourcekey=0-3yhUEEai4RDKqn1VVWw6RQ&gid=2013632178"
    
    req = urllib.request.Request(url)
    req.add_header("Authorization", f"Bearer {token}")
    
    print(f"Fetching spreadsheet from {url}...")
    try:
        context = ssl._create_unverified_context()
        with urllib.request.urlopen(req, context=context) as response:
            data = response.read()
            csv_text = data.decode('utf-8')
            print("Successfully fetched spreadsheet content!")
            print("-" * 60)
            print("Preview of first 800 chars:")
            print(csv_text[:800])
            print("-" * 60)
            
            os.makedirs("data", exist_ok=True)
            with open("data/spreadsheet_data.csv", "w", encoding="utf-8") as f:
                f.write(csv_text)
            print("Saved to data/spreadsheet_data.csv")
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code} - {e.reason}")
        try:
            print(e.read().decode('utf-8', errors='ignore')[:1000])
        except Exception:
            pass
    except Exception as e:
        print(f"General Error: {e}")

if __name__ == "__main__":
    fetch_sheet()
