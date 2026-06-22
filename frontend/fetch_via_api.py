import google.auth
from google.auth.transport.requests import Request
import urllib.request
import urllib.error
import ssl
import json
import os

def fetch_via_api():
    print("Obtaining Google Auth credentials...")
    try:
        credentials, _ = google.auth.default(
            scopes=["https://www.googleapis.com/auth/spreadsheets.readonly", "https://www.googleapis.com/auth/cloud-platform"]
        )
        if not credentials.valid:
            credentials.refresh(Request())
        token = credentials.token
        print("Successfully obtained token!")
    except Exception as e:
        print(f"Error obtaining credentials: {e}")
        return

    spreadsheet_id = "1BEor0DsjyBPeuAup3HQ2poXHdYfxbPrwwPgwrcZabUo"
    
    # First, let's get spreadsheet metadata to find sheet names
    meta_url = f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}"
    req = urllib.request.Request(meta_url)
    req.add_header("Authorization", f"Bearer {token}")
    
    print(f"Fetching spreadsheet metadata from {meta_url}...")
    context = ssl._create_unverified_context()
    try:
        with urllib.request.urlopen(req, context=context) as response:
            meta = json.loads(response.read().decode('utf-8'))
            print("Successfully loaded spreadsheet metadata!")
            print("Spreadsheet Title:", meta.get("properties", {}).get("title"))
            sheets = meta.get("sheets", [])
            print(f"Found {len(sheets)} sheets:")
            for s in sheets:
                props = s.get("properties", {})
                print(f"- Sheet Title: '{props.get('title')}', ID: {props.get('sheetId')}")
            
            # Let's read values of the first sheet
            first_sheet_title = sheets[0].get("properties", {}).get("title") if sheets else "Sheet1"
            # Encode sheet title for URL
            encoded_title = urllib.parse.quote(first_sheet_title)
            val_url = f"https://sheets.googleapis.com/v4/spreadsheets/{spreadsheet_id}/values/{encoded_title}!A1:Z200"
            
            val_req = urllib.request.Request(val_url)
            val_req.add_header("Authorization", f"Bearer {token}")
            
            print(f"Fetching sheet values from {val_url}...")
            with urllib.request.urlopen(val_req, context=context) as val_response:
                val_data = json.loads(val_response.read().decode('utf-8'))
                print("Successfully fetched values!")
                values = val_data.get("values", [])
                print(f"Fetched {len(values)} rows.")
                if values:
                    print("Headers:", values[0])
                    print("Row 1 Preview:", values[1] if len(values) > 1 else "None")
                
                os.makedirs("data", exist_ok=True)
                with open("data/sheet_values.json", "w", encoding="utf-8") as f:
                    json.dump(val_data, f, indent=2)
                print("Saved values to data/sheet_values.json")
                
    except urllib.error.HTTPError as e:
        print(f"HTTP Error: {e.code} - {e.reason}")
        try:
            print(e.read().decode('utf-8', errors='ignore')[:1000])
        except Exception:
            pass
    except Exception as e:
        print(f"General Error: {e}")

if __name__ == "__main__":
    fetch_via_api()
