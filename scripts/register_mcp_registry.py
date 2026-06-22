# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Programmatic script to register the custom People Ops MCP server toolspec with Google Cloud Agent Registry."""

import sys
import os
import json
import time
import requests
import google.auth
from google.auth.transport.requests import Request

# Path setup
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLSPEC_PATH = os.path.join(BASE_DIR, "data", "toolspec.json")


def log(msg: str):
  """Prints a message to stderr for clean diagnostic tracking."""
  sys.stderr.write(f"[register_mcp_registry] {msg}\n")
  sys.stderr.flush()


def main():
  # 1. Load toolspec.json
  if not os.path.exists(TOOLSPEC_PATH):
    log(f"Error: toolspec.json not found at {TOOLSPEC_PATH}")
    sys.exit(1)

  with open(TOOLSPEC_PATH, "r", encoding="utf-8") as f:
    try:
      toolspec = json.load(f)
    except Exception as e:
      log(f"Error parsing toolspec.json: {str(e)}")
      sys.exit(1)

  log(f"Loaded toolspec.json successfully. Found {len(toolspec.get('tools', []))} tools.")

  # 2. Acquire OAuth 2.0 Application Default Credentials (ADC)
  try:
    credentials, project = google.auth.default()
    credentials.refresh(Request())
    token = credentials.token
    log(f"Authenticated successfully for project: {project}")
  except Exception as e:
    log(f"Error acquiring GCP credentials: {str(e)}")
    log("Please ensure application default credentials are configured.")
    sys.exit(1)

  # Service details
  service_id = "people-ops-mcp-service"
  display_name = "People Ops MCP Server"
  location = "global"  # Target engine location
  server_url = "http://127.0.0.1:8000/api/mcp"  # Standard loopback proxy endpoint

  headers = {
      "Authorization": f"Bearer {token}",
      "Content-Type": "application/json",
  }

  base_url = f"https://agentregistry.googleapis.com/v1alpha/projects/{project}/locations/{location}/services"
  service_url = f"{base_url}/{service_id}"

  # 3. Check if service already exists
  log(f"Checking if service '{service_id}' already exists in Agent Registry...")
  response = requests.get(service_url, headers=headers)

  if response.status_code == 200:
    log(f"Service '{service_id}' exists. Deleting it to ensure a clean re-registration...")
    del_response = requests.delete(service_url, headers=headers)
    if del_response.status_code in [200, 202]:
      log("Deletion operation triggered successfully. Waiting for propagation...")
      time.sleep(3)  # Short sleep for operation processing
    else:
      log(f"Warning: Failed to trigger delete operation (Status: {del_response.status_code})")
      log(del_response.text)

  # 4. Construct create payload
  payload = {
      "displayName": display_name,
      "mcpServerSpec": {"type": "TOOL_SPEC", "content": toolspec},
      "interfaces": [{"url": server_url, "protocolBinding": "JSONRPC"}],
  }

  # 5. Create service in Agent Registry
  create_url = f"{base_url}?serviceId={service_id}"
  log(f"Registering MCP server toolspec to Agent Registry...")
  log(f"URL: {create_url}")

  create_response = requests.post(create_url, headers=headers, json=payload)

  if create_response.status_code == 200:
    log("Registration request accepted successfully!")
    log("Response details:")
    print(json.dumps(create_response.json(), indent=2))
    log("People Ops MCP Server has been successfully registered on Google Enterprise Agent Registry!")
  else:
    log(f"Error registering service (Status: {create_response.status_code})")
    log(create_response.text)
    sys.exit(1)


if __name__ == "__main__":
  main()
