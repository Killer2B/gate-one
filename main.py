import os
import time
import json
import requests
from dotenv import load_dotenv
from msal import PublicClientApplication

# Load env vars
load_dotenv()
CLIENT_ID = os.getenv("CLIENT_ID")
TENANT_ID = os.getenv("TENANT_ID", "organizations")  # "organizations" works for Work/School accounts
PAGE_SIZE = int(os.getenv("PAGE_SIZE", "50"))

if not CLIENT_ID:
    raise SystemExit("Please set CLIENT_ID in .env (see .env.example).")

# Microsoft Graph constants
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
SCOPES = ["User.Read", "Files.Read", "offline_access"]  # minimal scopes for reading your own OneDrive files
GRAPH_BASE = "https://graph.microsoft.com/v1.0"

def acquire_token_device_code():
    app = PublicClientApplication(client_id=CLIENT_ID, authority=AUTHORITY)
    # Try cache first (silent)
    accounts = app.get_accounts()
    if accounts:
        result = app.acquire_token_silent(SCOPES, account=accounts[0])
        if result and "access_token" in result:
            return result["access_token"]
    # Fallback to device code flow
    flow = app.initiate_device_flow(scopes=SCOPES)
    if "user_code" not in flow:
        raise RuntimeError("Failed to create device flow. Check app registration settings.")
    print("=== Device Code Login ===")
    print(flow["message"])  # tells the user to visit https://microsoft.com/devicelogin and enter code
    result = app.acquire_token_by_device_flow(flow)
    if "access_token" not in result:
        raise RuntimeError(f"Failed to obtain token: {result.get('error_description')}")
    return result["access_token"]

def graph_get(url, token, params=None, max_retries=5):
    """GET with simple throttling/backoff handling."""
    backoff = 1.5
    for attempt in range(1, max_retries + 1):
        resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, params=params)
        if resp.status_code == 429 or resp.status_code == 503 or resp.status_code == 504:
            retry_after = int(resp.headers.get("Retry-After", "0"))
            wait_for = retry_after if retry_after > 0 else backoff ** attempt
            print(f"Throttled (status {resp.status_code}). Waiting {wait_for:.1f}s before retry {attempt}/{max_retries}...")
            time.sleep(wait_for)
            continue
        resp.raise_for_status()
        return resp.json()
    raise RuntimeError("Max retries exceeded. Please try again later.")

def list_root_items(token, page_size=50):
    print("Listing items from your OneDrive root...")
    url = f"{GRAPH_BASE}/me/drive/root/children"
    params = {"$top": page_size}
    data = graph_get(url, token, params=params)
    items = data.get("value", [])
    # Handle pagination if present
    next_link = data.get("@odata.nextLink")
    while next_link and len(items) < page_size:
        data = graph_get(next_link, token)
        items.extend(data.get("value", []))
        next_link = data.get("@odata.nextLink")
    return items[:page_size]

def main():
    token = acquire_token_device_code()
    items = list_root_items(token, PAGE_SIZE)
    if not items:
        print("No items found in your OneDrive root.")
        return
    print(f"Found {len(items)} item(s):")
    for it in items:
        name = it.get("name")
        size = it.get("size")
        is_folder = it.get("folder") is not None
        print(f"- {'[Folder]' if is_folder else '[File]  '} {name} ({size} bytes)" if size is not None else f"- {'[Folder]' if is_folder else '[File]  '} {name}")
    # Save a JSON snapshot for reference
    snapshot_path = "one_drive_root_snapshot.json"
    with open(snapshot_path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print(f"\nA JSON snapshot was saved to {snapshot_path}")

if __name__ == "__main__":
    main()
