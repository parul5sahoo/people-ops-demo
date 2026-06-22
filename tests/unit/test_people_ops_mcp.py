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
"""Unit tests for the People Ops MCP server tools."""

import json
from scripts.people_ops_mcp import list_rubrics, get_rubric_details, _handle_json_rpc


def test_list_rubrics() -> None:
  """Verifies that list_rubrics lists all available rubrics correctly."""
  result = list_rubrics()
  assert "=== Interview Rubrics ===" in result
  assert "JOB-FE-01" in result
  assert "Senior Frontend Engineer" in result
  assert "rubric_JOB-FE-01.md" in result


def test_get_rubric_details() -> None:
  """Verifies that get_rubric_details retrieves a rubric's content correctly."""
  result = get_rubric_details("JOB-FE-01")
  assert "Interview Rubric: Senior Frontend Engineer (JOB-FE-01)" in result
  assert "Avery's Keyword Listening Guide" in result
  assert "1-5 Scoring Rubric" in result


def test_get_rubric_details_invalid() -> None:
  """Verifies that get_rubric_details returns an error for invalid Job ID."""
  result = get_rubric_details("INVALID-JOB-ID")
  assert "Error:" in result


def test_handle_json_rpc_list_rubrics() -> None:
  """Verifies that JSON-RPC handles list_rubrics tool call correctly."""
  request = {
      "jsonrpc": "2.0",
      "id": 1,
      "method": "tools/call",
      "params": {"name": "list_rubrics", "arguments": {}},
  }
  response_str = _handle_json_rpc(json.dumps(request))
  response = json.loads(response_str)
  assert response["jsonrpc"] == "2.0"
  assert response["id"] == 1
  assert "result" in response
  assert not response["result"]["isError"]
  content = response["result"]["content"]
  assert len(content) == 1
  assert content[0]["type"] == "text"
  assert "=== Interview Rubrics ===" in content[0]["text"]
