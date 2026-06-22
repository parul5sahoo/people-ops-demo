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
"""A standalone, zero-dependency JSON-RPC 2.0 stdio MCP server exposing tools for accessing People Ops relational CSV data."""

import sys
import json
import csv
import os

# Base directory setup
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")


def _log(message: str):
  """Logs a diagnostic message to stderr to prevent corrupting the JSON-RPC stdio channel.

  Args:
    message: The log message to output.
  """
  sys.stderr.write(f"[people_ops_mcp] {message}\n")
  sys.stderr.flush()


def _read_csv(filename: str) -> list[dict]:
  """Reads and parses a CSV file from the data directory.

  Args:
    filename: The name of the CSV file.

  Returns:
    A list of dictionaries representing the rows in the CSV.
  """
  path = os.path.join(DATA_DIR, filename)
  if not os.path.exists(path):
    _log(f"File not found: {path}")
    return []

  try:
    with open(path, "r", encoding="utf-8") as f:
      reader = csv.DictReader(f)
      return list(reader)
  except Exception as e:
    _log(f"Error reading CSV {filename}: {str(e)}")
    return []


def list_candidates() -> str:
  """Lists all candidates in the system with their ID, name, role, and stage.

  Returns:
    A formatted string list of candidates.
  """
  rows = _read_csv("candidates.csv")
  if not rows:
    return "No candidates found in the database."

  output = ["=== Candidates List ==="]
  for row in rows:
    output.append(
        f"ID: {row['candidate_id']} | Name: {row['name']} | Role: {row['role']} | Stage: {row['interview_stage']}"
    )
  return "\n".join(output)


def get_candidate_details(candidate_id: str) -> str:
  """Retrieves full details for a specific candidate by candidate_id, merging resume skills and experience.

  Args:
    candidate_id: The unique ID of the candidate (e.g. CAND-001).

  Returns:
    A formatted string detailing the candidate's profile.
  """
  candidates = _read_csv("candidates.csv")
  candidate = None
  for c in candidates:
    if c["candidate_id"] == candidate_id:
      candidate = c
      break

  if not candidate:
    return f"Error: Candidate with ID '{candidate_id}' not found."

  # Fetch resume details
  resumes = _read_csv("resumes.csv")
  resume = None
  for r in resumes:
    if r["candidate_id"] == candidate_id:
      resume = r
      break

  output = [
      f"=== Candidate Profile: {candidate['name']} ({candidate_id}) ===",
      f"Email: {candidate['email']}",
      f"Phone: {candidate['phone'] or 'N/A'}",
      f"Timezone: {candidate['timezone']}",
      f"Applied Role: {candidate['role']}",
      f"Interview Stage: {candidate['interview_stage']}",
      f"Availability Slots: {candidate['availability']}",
      f"Recruiter Notes: {candidate['notes'] or 'None'}",
  ]

  if resume:
    output.extend([
        "\n=== Resume Integration ===",
        f"Extracted Experience: {resume['extracted_experience_years']} years",
        f"Extracted Skills: {resume['extracted_skills']}",
        f"Resume Snippet: {resume['resume_text_snippet']}",
    ])
  else:
    output.append("\nNo resume details found in the system for this candidate.")

  return "\n".join(output)


def list_jobs() -> str:
  """Lists all available enterprise job postings in the system.

  Returns:
    A formatted string list of jobs.
  """
  rows = _read_csv("jobs.csv")
  if not rows:
    return "No job postings found in the database."

  output = ["=== Enterprise Job Postings ==="]
  for row in rows:
    output.append(
        f"ID: {row['job_id']} | Title: {row['title']} | Department: {row['department']}"
    )
  return "\n".join(output)


def get_job_details(job_id: str) -> str:
  """Retrieves complete details for a specific job posting.

  Args:
    job_id: The unique ID of the job (e.g. JOB-FE-01).

  Returns:
    A formatted string detailing the job posting.
  """
  jobs = _read_csv("jobs.csv")
  job = None
  for j in jobs:
    if j["job_id"] == job_id:
      job = j
      break

  if not job:
    return f"Error: Job posting with ID '{job_id}' not found."

  output = [
      f"=== Job Posting: {job['title']} ({job_id}) ===",
      f"Department: {job['department']}",
      f"Minimum Experience: {job['min_experience_years']} years",
      f"Required Skills: {job['required_skills']}",
      f"Preferred Skills: {job['preferred_skills']}",
      f"Description: {job['description']}",
  ]
  return "\n".join(output)


def list_benchmarks() -> str:
  """Lists all employee top performer benchmarks in the system.

  Returns:
    A formatted string list of benchmarks.
  """
  rows = _read_csv("benchmarks.csv")
  if not rows:
    return "No performer benchmarks found in the database."

  output = ["=== Employee Benchmarks ==="]
  for row in rows:
    output.append(
        f"ID: {row['employee_id']} | Role: {row['current_role']} | Matched Job ID: {row['matched_job_id']} | Rating: {row['performance_rating']}"
    )
  return "\n".join(output)


def get_benchmark_details(employee_id: str) -> str:
  """Retrieves complete details for a specific employee benchmark.

  Args:
    employee_id: The unique ID of the employee (e.g. EMP-501).

  Returns:
    A formatted string detailing the benchmark profile.
  """
  benchmarks = _read_csv("benchmarks.csv")
  benchmark = None
  for b in benchmarks:
    if b["employee_id"] == employee_id:
      benchmark = b
      break

  if not benchmark:
    return f"Error: Employee benchmark with ID '{employee_id}' not found."

  output = [
      f"=== Employee Benchmark: {employee_id} ===",
      f"Current Role: {benchmark['current_role']}",
      f"Matched Job ID: {benchmark['matched_job_id']}",
      f"Tenure at Company: {benchmark['years_at_company']} years",
      f"Total Experience: {benchmark['total_experience_years']} years",
      f"Skills & Competencies: {benchmark['skills']}",
      f"Performance Rating: {benchmark['performance_rating']}",
      f"Background Summary: {benchmark['background_summary']}",
  ]
  return "\n".join(output)


def list_rubrics() -> str:
  """Lists all available interview rubrics in the system, mapping them to Job IDs.

  Returns:
    A formatted string list of interview rubrics.
  """
  rubrics_dir = os.path.join(DATA_DIR, "rubrics")
  if not os.path.exists(rubrics_dir):
    return "No rubrics directory found."

  try:
    files = sorted(os.listdir(rubrics_dir))
  except Exception as e:
    _log(f"Error listing rubrics directory: {str(e)}")
    return f"Error listing rubrics: {str(e)}"

  output = ["=== Interview Rubrics ==="]
  jobs = _read_csv("jobs.csv")
  jobs_map = {j["job_id"]: j["title"] for j in jobs}

  for file in files:
    if file.startswith("rubric_") and file.endswith(".md"):
      job_id = file[7:-3]
      job_title = jobs_map.get(job_id, "Unknown Role")
      output.append(f"Job ID: {job_id} | Role: {job_title} | File: {file}")

  if len(output) == 1:
    return "No rubrics found in the directory."

  return "\n".join(output)


def get_rubric_details(job_id: str) -> str:
  """Retrieves the complete Markdown contents of the interview rubric for a specific Job ID.

  Args:
    job_id: The unique ID of the job posting (e.g. JOB-FE-01).

  Returns:
    The markdown content of the rubric, or an error message.
  """
  filename = f"rubric_{job_id}.md"
  path = os.path.join(DATA_DIR, "rubrics", filename)
  if not os.path.exists(path):
    return f"Error: Interview rubric for Job ID '{job_id}' not found (tried {filename})."

  try:
    with open(path, "r", encoding="utf-8") as f:
      return f.read()
  except Exception as e:
    _log(f"Error reading rubric file {filename}: {str(e)}")
    return f"Error reading rubric for '{job_id}': {str(e)}"


def _handle_json_rpc(request_str: str) -> str:
  """Parses a raw JSON-RPC request, executes the corresponding tool, and formats the JSON-RPC response.

  Args:
    request_str: The raw JSON string representing the RPC request.

  Returns:
    The JSON string representing the RPC response.
  """
  try:
    req = json.loads(request_str)
  except Exception as e:
    return json.dumps({
        "jsonrpc": "2.0",
        "id": None,
        "error": {"code": -32700, "message": f"Parse error: {str(e)}"},
    })

  if not isinstance(req, dict):
    return json.dumps({
        "jsonrpc": "2.0",
        "id": None,
        "error": {"code": -32600, "message": "Invalid Request: Must be a JSON object"},
    })

  method = req.get("method")
  req_id = req.get("id")

  # 1. Handle initialize request
  if method == "initialize":
    return json.dumps({
        "jsonrpc": "2.0",
        "id": req_id,
        "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "people-ops-mcp", "version": "1.0.0"},
        },
    })

  # 2. Handle initialized notifications (no response required)
  if method == "notifications/initialized":
    return ""

  # 3. List tools
  if method == "tools/list":
    tools = [
        {
            "name": "list_candidates",
            "description": "Lists all candidates in the system with their ID, name, role, and current interview stage.",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "get_candidate_details",
            "description": "Retrieves full details for a specific candidate by candidate_id, including contact details, timezone, availability slots, notes, and merges in resume skills/experience/snippet.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "candidate_id": {
                        "type": "string",
                        "description": "The unique ID of the candidate (e.g. CAND-001)",
                    }
                },
                "required": ["candidate_id"],
            },
        },
        {
            "name": "list_jobs",
            "description": "Lists all available enterprise job postings with basic info.",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "get_job_details",
            "description": "Retrieves complete details for a specific job posting by job_id.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The unique ID of the job posting (e.g. JOB-FE-01)",
                    }
                },
                "required": ["job_id"],
            },
        },
        {
            "name": "list_benchmarks",
            "description": "Lists all top performer employee benchmarks with basic info.",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "get_benchmark_details",
            "description": "Retrieves complete details for a specific employee benchmark by employee_id.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "employee_id": {
                        "type": "string",
                        "description": "The unique ID of the employee benchmark (e.g. EMP-501)",
                    }
                },
                "required": ["employee_id"],
            },
        },
        {
            "name": "list_rubrics",
            "description": "Lists all available interview rubrics in the system, mapping them to Job IDs.",
            "inputSchema": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
        {
            "name": "get_rubric_details",
            "description": "Retrieves the complete Markdown contents of the interview rubric for a specific Job ID.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The unique ID of the job posting (e.g. JOB-FE-01)",
                    }
                },
                "required": ["job_id"],
            },
        },
    ]
    return json.dumps({"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}})

  # 4. Execute tool call
  if method == "tools/call":
    params = req.get("params", {})
    name = params.get("name")
    arguments = params.get("arguments", {})

    _log(f"Calling tool: {name} with args {arguments}")
    result_text = ""
    is_error = False

    try:
      if name == "list_candidates":
        result_text = list_candidates()
      elif name == "get_candidate_details":
        cand_id = arguments.get("candidate_id")
        if not cand_id:
          result_text = "Error: Missing required argument 'candidate_id'"
          is_error = True
        else:
          result_text = get_candidate_details(cand_id)
      elif name == "list_jobs":
        result_text = list_jobs()
      elif name == "get_job_details":
        jb_id = arguments.get("job_id")
        if not jb_id:
          result_text = "Error: Missing required argument 'job_id'"
          is_error = True
        else:
          result_text = get_job_details(jb_id)
      elif name == "list_benchmarks":
        result_text = list_benchmarks()
      elif name == "get_benchmark_details":
        emp_id = arguments.get("employee_id")
        if not emp_id:
          result_text = "Error: Missing required argument 'employee_id'"
          is_error = True
        else:
          result_text = get_benchmark_details(emp_id)
      elif name == "list_rubrics":
        result_text = list_rubrics()
      elif name == "get_rubric_details":
        jb_id = arguments.get("job_id")
        if not jb_id:
          result_text = "Error: Missing required argument 'job_id'"
          is_error = True
        else:
          result_text = get_rubric_details(jb_id)
      else:
        return json.dumps({
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {
                "code": -32601,
                "message": f"Method not found: Tool '{name}' does not exist.",
            },
        })
    except Exception as ex:
      result_text = f"Internal Exception running tool '{name}': {str(ex)}"
      is_error = True

    return json.dumps({
        "jsonrpc": "2.0",
        "id": req_id,
        "result": {
            "content": [{"type": "text", "text": result_text}],
            "isError": is_error,
        },
    })

  # Handle other standard JSON-RPC methods or error out
  return json.dumps({
      "jsonrpc": "2.0",
      "id": req_id,
      "error": {"code": -32601, "message": f"Method not found: '{method}'"},
  })


def main():
  """Starts the main stdio read-eval-print loop (REPL) for MCP JSON-RPC messages."""
  _log("Starting People Ops JSON-RPC stdio MCP server...")
  try:
    for line in sys.stdin:
      line = line.strip()
      if not line:
        continue
      response_str = _handle_json_rpc(line)
      if response_str:
        sys.stdout.write(response_str + "\n")
        sys.stdout.flush()
  except Exception as e:
    _log(f"Fatal error in main loop: {str(e)}")


if __name__ == "__main__":
  main()
