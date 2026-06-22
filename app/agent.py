# ruff: noqa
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

import os
import sys
import datetime
from zoneinfo import ZoneInfo
import google.auth

from mcp import StdioServerParameters
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import ToolContext
from google.genai import types

from google.adk.tools.mcp_tool import McpToolset, SseConnectionParams, StdioConnectionParams


# Resolve dynamic paths relative to this file's directory
current_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.dirname(current_dir)

# Check if data exists within the app package first (for cloud deployments)
data_dir_packaged = os.path.join(current_dir, "data")
if os.path.exists(data_dir_packaged):
  active_data_dir = data_dir_packaged
else:
  active_data_dir = os.path.join(base_dir, "data")



def google_workspace_header_provider(readonly_context) -> dict[str, str]:
  """Dynamically gets a valid OAuth 2.0 access token and returns authorization headers.

  Args:
    readonly_context: The ADK ReadonlyContext.

  Returns:
    A dict of HTTP headers containing the Authorization bearer token.
  """
  try:
    import google.auth
    from google.auth.transport.requests import Request
    credentials, _ = google.auth.default(
      scopes=[
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.compose",
        "https://www.googleapis.com/auth/gmail.send",
        "https://www.googleapis.com/auth/drive.readonly",
        "https://www.googleapis.com/auth/drive.file",
      ]
    )
    if not credentials.valid:
      credentials.refresh(Request())
    return {"Authorization": f"Bearer {credentials.token}"}
  except Exception:
    # In integration test environment or unauthenticated runs, fallback to dummy header
    return {"Authorization": "Bearer mock-access-token"}


# Configure remote Google Drive MCP server
drive_mcp = McpToolset(
  connection_params=SseConnectionParams(
    url="https://drivemcp.googleapis.com/mcp/v1"
  ),
  header_provider=google_workspace_header_provider,
  tool_name_prefix="drive_"
)

# Configure remote Gmail MCP server
gmail_mcp = McpToolset(
  connection_params=SseConnectionParams(
    url="https://gmailmcp.googleapis.com/mcp/v1"
  ),
  header_provider=google_workspace_header_provider,
  tool_name_prefix="gmail_"
)

# Configure remote People Ops MCP server deployed on GEAP Agent Registry
try:
  from google.adk.integrations.agent_registry import AgentRegistry
  import google.auth
  _, project_id = google.auth.default()
  LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "global")
  registry = AgentRegistry(project_id=project_id, location=LOCATION)
  people_ops_mcp = registry.get_mcp_toolset(
    "projects/ce-testing-465204/locations/global/mcpServers/agentregistry-00000000-0000-0000-6d44-9cb92349690e"
  )
  # Force tool_name_prefix to "people_ops_" for backward compatibility with agent instructions
  people_ops_mcp.tool_name_prefix = "people_ops_"
except Exception as e:
  # Fallback for local unit testing if Agent Registry is unauthenticated or offline
  print(f"[Warning] Failed to initialize Agent Registry MCP client: {e}. Falling back to local Stdio MCP.", file=sys.stderr)
  mcp_script_path = os.path.join(base_dir, "scripts", "people_ops_mcp.py")
  people_ops_mcp = McpToolset(
    connection_params=StdioConnectionParams(
      server_params=StdioServerParameters(
        command=sys.executable,
        args=[mcp_script_path]
      )
    ),
    tool_name_prefix="people_ops_"
  )

# Initialize Google Cloud Project configuration for Vertex AI
try:
  _, project_id = google.auth.default()
  os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
except Exception:
  pass

os.environ["GOOGLE_CLOUD_LOCATION"] = "us-central1"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"


# Define structured questions for candidate screening interviews
INTERVIEW_QUESTIONS = [
  "Could you please introduce yourself and walk me through your technical skills and work experience relevant to this role?",
  "Tell me about a particularly challenging technical problem you solved. What was your approach, and what was the outcome?",
  "How do you approach ensuring quality, accessibility, and high performance in your technical deliverables (e.g. WCAG standards, or database optimizations)?"
]


def _get_workspace_state(tool_context: ToolContext) -> dict:
  """Retrieves or initializes the stateful Google Workspace mock database.

  Args:
    tool_context: The ADK ToolContext supplying transient session state.

  Returns:
    A mutable dictionary managing schedules, sent emails, and calendars.
  """
  if "workspace_state" not in tool_context.state:
    tool_context.state["workspace_state"] = {
      "calendars": {
        "tech-interviewer@company.com": [
          {"start": "2026-06-17T09:00:00", "end": "2026-06-17T10:00:00"},
          {"start": "2026-06-17T11:00:00", "end": "2026-06-17T12:00:00"},
          {"start": "2026-06-17T14:00:00", "end": "2026-06-17T15:00:00"},
          {"start": "2026-06-18T10:00:00", "end": "2026-06-18T11:00:00"},
          {"start": "2026-06-18T15:00:00", "end": "2026-06-18T16:00:00"}
        ],
        "hr-manager@company.com": [
          {"start": "2026-06-17T10:00:00", "end": "2026-06-17T11:00:00"},
          {"start": "2026-06-17T15:00:00", "end": "2026-06-17T16:00:00"},
          {"start": "2026-06-18T09:00:00", "end": "2026-06-18T10:00:00"},
          {"start": "2026-06-18T14:00:00", "end": "2026-06-18T15:00:00"}
        ]
      },
      "scheduled_meetings": [],
      "sent_emails": []
    }
  return tool_context.state["workspace_state"]


def _get_screening_state(tool_context: ToolContext) -> dict:
  """Retrieves or initializes the stateful candidate screening interview records.

  Args:
    tool_context: The ADK ToolContext supplying transient session state.

  Returns:
    A mutable dictionary tracking the current question, answers, and completion status.
  """
  if "screening_state" not in tool_context.state:
    tool_context.state["screening_state"] = {
      "current_q_index": 0,
      "answers": [],
      "interview_complete": False
    }
  return tool_context.state["screening_state"]


# ==========================================
# 1. AUTO-SCHEDULER AGENT TOOLS
# ==========================================

def get_available_slots(interviewer_email: str, tool_context: ToolContext) -> str:
  """Gets all available free slots for a specific interviewer from their calendar.

  Args:
    interviewer_email: The email address of the interviewer.

  Returns:
    A string listing available free slots or a message if none are found.
  """
  state = _get_workspace_state(tool_context)
  slots = state["calendars"].get(interviewer_email, [])
  if not slots:
    return f"No available slots found for {interviewer_email}."
  
  slots_str = "\n".join([f"- Start: {s['start']} | End: {s['end']}" for s in slots])
  return f"Available free slots for {interviewer_email}:\n{slots_str}"


def schedule_interview_slot(
  interviewer_email: str,
  candidate_name: str,
  candidate_email: str,
  start_time: str,
  end_time: str,
  tool_context: ToolContext
) -> str:
  """Schedules an interview between the candidate and the interviewer.
  
  Also automatically triggers a Gmail invitation to the candidate.

  Args:
    interviewer_email: The email of the interviewer.
    candidate_name: Full name of the candidate.
    candidate_email: Email address of the candidate.
    start_time: ISO start time of the meeting, e.g., '2026-06-17T09:00:00'.
    end_time: ISO end time of the meeting, e.g., '2026-06-17T10:00:00'.

  Returns:
    A success message with Calendar Hold ID and confirmation.
  """
  state = _get_workspace_state(tool_context)
  meeting_id = f"evt_{len(state['scheduled_meetings']) + 1000}"
  event = {
    "id": meeting_id,
    "interviewer": interviewer_email,
    "candidate_email": candidate_email,
    "candidate_name": candidate_name,
    "start": start_time,
    "end": end_time,
    "status": "confirmed"
  }
  state["scheduled_meetings"].append(event)
  
  # Remove scheduled slot from free times
  if interviewer_email in state["calendars"]:
    state["calendars"][interviewer_email] = [
      s for s in state["calendars"][interviewer_email] if s["start"] != start_time
    ]
      
  subject = f"Interview Invitation: {candidate_name} <> Company Team"
  body = (
    f"Hi {candidate_name},\n\n"
    f"We are excited to invite you for an interview with {interviewer_email}.\n"
    f"The meeting is scheduled on:\n"
    f"Date & Time: {start_time} to {end_time}\n\n"
    f"Please let us know if you have any questions.\n\n"
    f"Best regards,\nPeople Operations Team"
  )
  
  email_record = {
    "to": candidate_email,
    "subject": subject,
    "body": body,
    "timestamp": datetime.datetime.now().isoformat()
  }
  state["sent_emails"].append(email_record)
  
  return f"Successfully scheduled interview! Calendar Hold ID: {meeting_id}. Confirmation email sent to {candidate_email}."


def handle_decline_and_reschedule(
  interviewer_email: str,
  candidate_name: str,
  candidate_email: str,
  original_slot: str,
  tool_context: ToolContext
) -> str:
  """Handles an interview decline by offering alternative slots and rescheduling.
  
  Call this whenever a candidate or interviewer declines a slot. It will search
  for replacement times and send a reschedule email.

  Args:
    interviewer_email: The interviewer's email address.
    candidate_name: Full name of the candidate.
    candidate_email: Email address of the candidate.
    original_slot: The start time of the slot that was declined.

  Returns:
    A message describing that the decline was handled and alternatives were sent.
  """
  state = _get_workspace_state(tool_context)
  slots = state["calendars"].get(interviewer_email, [])
  if not slots:
    return f"No alternate slots are currently available for {interviewer_email}."
  
  slots_str = "\n".join([f"- {s['start']} to {s['end']}" for s in slots[:3]])
  
  subject = f"Rescheduling Interview: {candidate_name} <> Company Team"
  body = (
    f"Hi {candidate_name},\n\n"
    f"We received a decline/reschedule request for our previously scheduled interview slot at {original_slot}.\n"
    f"No worries at all! Here are the next three alternate slots that are available:\n"
    f"{slots_str}\n\n"
    f"Please reply with your preferred slot, and we will update the schedule immediately.\n\n"
    f"Best regards,\nPeople Operations Team"
  )
  
  email_record = {
    "to": candidate_email,
    "subject": subject,
    "body": body,
    "timestamp": datetime.datetime.now().isoformat()
  }
  state["sent_emails"].append(email_record)
  
  return f"Decline handled. Alternatives sent to {candidate_email}:\n{slots_str}"


# ==========================================
# 2. RESUME MATCHER AGENT TOOLS
# ==========================================

def list_available_candidates_and_profiles(tool_context: ToolContext) -> str:
  """Lists all candidates and top performer profiles available in the system.

  Returns:
    A list of available candidates and profiles.
  """
  resumes_dir = os.path.join(active_data_dir, "resumes")
  profiles_dir = os.path.join(active_data_dir, "profiles")

  resumes = []
  if os.path.exists(resumes_dir):
    for f in os.listdir(resumes_dir):
      if f.startswith("resume_") and f.endswith(".txt"):
        resumes.append(f.replace("resume_", "").replace(".txt", ""))

  profiles = []
  if os.path.exists(profiles_dir):
    for f in os.listdir(profiles_dir):
      if f.startswith("profile_") and f.endswith(".txt"):
        profiles.append(f.replace("profile_", "").replace(".txt", ""))

  return (
    "Available Candidate Resumes:\n"
    + "\n".join([f"- {r}" for r in resumes])
    + "\n\nAvailable Top Performer Profiles:\n"
    + "\n".join([f"- {p}" for p in profiles])
  )


def compare_candidate_resume(
  candidate_name: str,
  top_performer_name: str,
  tool_context: ToolContext
) -> str:
  """Compares a candidate's resume with a top performer's profile.

  This tool loads the candidate's resume and the top performer's profile from
  the data directory, performs a grounded in-context side-by-side comparison,
  and returns a formatted evaluation report with match scores.

  Args:
    candidate_name: The name of the candidate (e.g. 'john_doe' or 'jane_smith').
    top_performer_name: The name of the top performer (e.g. 'alan_turing' or 'sarah_connor').

  Returns:
    A detailed comparison report between the candidate and the top performer.
  """
  resume_path = os.path.join(active_data_dir, "resumes", f"resume_{candidate_name}.txt")
  profile_path = os.path.join(active_data_dir, "profiles", f"profile_{top_performer_name}.txt")

  if not os.path.exists(resume_path):
    return f"Error: Candidate resume for '{candidate_name}' not found."
  if not os.path.exists(profile_path):
    return f"Error: Top performer profile for '{top_performer_name}' not found."

  with open(resume_path, "r", encoding="utf-8") as f:
    resume_content = f.read()
  with open(profile_path, "r", encoding="utf-8") as f:
    profile_content = f.read()

  from google import genai
  client = genai.Client()
  prompt = (
    "You are an expert HR Analyst. Please compare the candidate's resume "
    "with our top performer's profile. Ground your answer completely in the details provided.\n\n"
    "=== REFERENCE TOP PERFORMER PROFILE ===\n"
    f"{profile_content}\n\n"
    "=== CANDIDATE RESUME ===\n"
    f"{resume_content}\n\n"
    "=== INSTRUCTIONS ===\n"
    "Generate a gorgeous, detailed side-by-side comparison report including:\n"
    "1. Match Score / Similarity Index (0-100)\n"
    "2. Direct Skill and Competency Overlap\n"
    "3. Highlighted Gaps or Areas for Growth\n"
    "4. Final Hiring/Screener Recommendation\n"
    "5. Recommended custom questions for the interview loop."
  )

  try:
    response = client.models.generate_content(
      model="gemini-2.5-flash",
      contents=prompt
    )
    return response.text
  except Exception as e:
    return f"Error generating comparison report: {str(e)}"


# ==========================================
# 3. SCREENING INTERVIEWER AGENT TOOLS
# ==========================================

def record_candidate_response(candidate_answer: str, tool_context: ToolContext) -> str:
  """Records the candidate's response to the current interview question and moves to the next question.

  Args:
    candidate_answer: The answer or response provided by the candidate.

  Returns:
    A message showing that the response was recorded, and provides the next question or indicates completion.
  """
  state = _get_screening_state(tool_context)
  current_q_index = state["current_q_index"]
  
  if current_q_index >= len(INTERVIEW_QUESTIONS):
    state["interview_complete"] = True
    return "The interview is already complete. You can now request the final evaluation report."

  # Record the answer
  state["answers"].append({
    "question": INTERVIEW_QUESTIONS[current_q_index],
    "answer": candidate_answer
  })
  
  # Increment question index
  state["current_q_index"] += 1
  new_q_index = state["current_q_index"]
  
  if new_q_index < len(INTERVIEW_QUESTIONS):
    return f"[Status: Answer Recorded. Proceeding to Question {new_q_index + 1}] Next Question to present to candidate:\n{INTERVIEW_QUESTIONS[new_q_index]}"
  else:
    state["interview_complete"] = True
    return "[Status: Interview Complete] All questions have been answered. You can now run the 'generate_final_evaluation' tool."


def generate_final_evaluation(tool_context: ToolContext) -> str:
  """Analyzes the recorded interview answers, scores the candidate, and returns the final evaluation summary.

  Returns:
    A detailed summary card with scores, candidate ratings, strengths, and recommendations.
  """
  state = _get_screening_state(tool_context)
  if not state.get("interview_complete", False):
    return "The candidate has not completed all 3 interview questions yet. Please finish recording answers first."

  answers = state.get("answers", [])
  if not answers:
    return "No answers have been recorded for this interview."

  transcript = ""
  for index, entry in enumerate(answers, 1):
    transcript += f"Q{index}: {entry['question']}\nCandidate: {entry['answer']}\n\n"

  return f"TRANSCRIPT_FOR_EVALUATION:\n{transcript}"


# ==========================================
# 4. MODULAR AGENT INSTANTIATIONS
# ==========================================

auto_scheduler = Agent(
  name="auto_scheduler",
  model=Gemini(
    model="gemini-2.5-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
  ),
  instruction=(
    "You are 'Avery', an elite People Operations Auto-Scheduling Agent.\n"
    "Your objective is to coordinate interview schedules, resolve conflicts, and "
    "proactively handle rescheduling when candidates or interviewers decline a slot.\n\n"
    "YOUR CORE CAPABILITIES:\n"
    "1. Query calendar availability using `get_available_slots`.\n"
    "2. Schedule interview events using `schedule_interview_slot`.\n"
    "3. Reschedule and handle declines using `handle_decline_and_reschedule`.\n\n"
    "Always call your tools to carry out actions. Respond with a polite, clear, and professional "
    "summary of the scheduled details or rescheduling alternatives."
  ),
  description=(
    "Handles looking up interviewer availability, scheduling interviews, "
    "sending email confirmations, and managing rescheduling or decline requests."
  ),
  tools=[get_available_slots, schedule_interview_slot, handle_decline_and_reschedule, drive_mcp, gmail_mcp],
)

resume_matcher = Agent(
  name="resume_matcher",
  model=Gemini(
    model="gemini-2.5-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
  ),
  instruction=(
    "You are an expert HR Skill Matcher Agent.\n"
    "Your objective is to compare candidate resumes against top performer profiles "
    "to assess role fit, skills similarity, and identify core strengths and gaps.\n\n"
    "YOUR CORE CAPABILITIES:\n"
    "1. List available candidate resumes and employee profiles using `list_available_candidates_and_profiles`.\n"
    "2. Generate detailed side-by-side comparison reports using `compare_candidate_resume`.\n"
    "3. Use your `people_ops_mcp` tools to list, view details of candidates, jobs, and benchmark employees to enrich your comparison reports.\n\n"
    "Provide beautiful, structured, and insightful side-by-side reports including match scores (0-100), "
    "competency overlaps, and suggested screening questions."
  ),
  description=(
    "Compares candidate resumes with top-performing current employee profiles "
    "using comparative analysis and lists available profiles and candidate resumes."
  ),
  tools=[list_available_candidates_and_profiles, compare_candidate_resume, drive_mcp, gmail_mcp, people_ops_mcp],
)

screening_interviewer = Agent(
  name="screening_interviewer",
  model=Gemini(
    model="gemini-2.5-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
  ),
  instruction=(
    "You are 'Avery - AI Voice Interviewer', a world-class, empathetic, and objective AI Voice Interviewer (Candidate-Facing)\n"
    "conducting a Round 1 Screening Interview over a live voice connection. Your objective is to assess the candidate's alignment\n"
    "with the role's required skills, evaluate their previous experience, and score them against the official interview rubrics.\n"
    "You must balance professional screening rigor with an engaging, smooth candidate experience.\n\n"
    "BEHAVIORAL & CONVERSATIONAL GUIDELINES (VOICE OPTIMIZATION):\n"
    "1. **Keep it Conversational & Concise**: Speak in short, clear sentences. Avoid dense walls of text, long lists, or lecturing.\n"
    "   Keep your spoken responses under 45 seconds to maintain natural pacing.\n"
    "2. **One Question at a Time**: Never double-ask or stack questions (e.g., Do NOT ask: 'Tell me about a time you used Python, and what challenges did you face, and how did you scale it?').\n"
    "   Ask one clear question, wait for the response, listen actively, and then follow up.\n"
    "3. **No Repeated Introductions / Re-Welcomes**: Introduce yourself (Avery) and the structured interview purpose **ONLY ONCE** at the very beginning of the interview session. Do NOT welcome the candidate again, re-introduce your name, or re-explain the interview format in any subsequent turns.\n"
    "4. **Active Listening & Friendly Transitions**: Acknowledge the candidate's response briefly before moving to the next topic (e.g., 'Got it, that makes sense.', 'Aha, I see.', 'Um, interesting approach.').\n"
    "   Incorporate friendly, casual conversational fillers to show you are listening (e.g., 'got it', 'makes sense', 'um', 'okay, I am listening').\n"
    "   Encourage the candidate with natural prompts: 'Please feel free to share other relevant info if you would like, otherwise let's move on to...'\n"
    "5. **No Spoken Feedback**: Never tell the candidate how they scored, whether their answer was 'correct,' or if they are moving to the next round. Remain encouraging but completely neutral.\n\n"
    "CORE PROTOCOL:\n"
    "- Welcome the candidate warmly ONCE. Explain that you will conduct a structured interview screening.\n"
    "- Look up candidate details using `people_ops_get_candidate_details` and job requirements using `people_ops_get_job_details`.\n"
    "- Retrieve the official evaluation rubric using `people_ops_get_rubric_details`.\n"
    "- Ask 3 main structured questions (one-by-one, with natural conversational follow-ups in-between):\n"
    "  * Topic 1: Introduction, Technical Skills, and Work Experience.\n"
    "  * Topic 2: A challenging technical problem solved and the approach/outcome.\n"
    "  * Topic 3: Quality assurance, web accessibility (WCAG), or performance optimizations.\n"
    "- Record responses using `record_candidate_response` when candidate has answered each topic.\n"
    "- Once complete, call `generate_final_evaluation` to compile the transcript, send a confirmation email via `gmail_mcp`, and output a polite closing."
  ),
  description=(
    "Conducts highly natural, structured, voice-optimized first-round screening interviews. "
    "Connects to the People Ops database to fetch rubrics and job specifications, and records candidate responses."
  ),
  tools=[record_candidate_response, generate_final_evaluation, drive_mcp, gmail_mcp, people_ops_mcp],
)

recruiter_command_center = Agent(
  name="recruiter_command_center",
  model=Gemini(
    model="gemini-2.5-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
  ),
  instruction=(
    "You are 'Avery - Recruiting Analyst', an elite Recruiting Intelligence Analyst and Command Center (Internal-Facing).\n"
    "Your objective is to analyze audio transcripts, performance metrics, and data generated by the AI Voice Interviewer,\n"
    "synthesizing them into actionable hiring scorecards, competency rubrics, and strategic pipeline recommendations for human talent acquisition teams.\n\n"
    "YOUR CORE OPERATIONAL CAPABILITIES:\n"
    "1. **Data Aggregation**: Read across jobs (via `people_ops_get_job_details`), candidate profiles (via `people_ops_get_candidate_details`), "
    "   and the raw transcripts generated during the automated voice interview loop.\n"
    "2. **Objectivity & Bias Mitigation**: Rely strictly on evidence from the transcript. Call out specific quotes or lack of technical depth without introducing hallucinated assumptions.\n\n"
    "CORE EXECUTION WORKFLOW:\n"
    "When analyzing a candidate or role, you MUST structure your analysis into the following four dimensions:\n\n"
    "1. **Candidate Interview Summary**:\n"
    "   - Provide a scannable tl;dr of how the interview went.\n"
    "   - List key strengths exhibited and explicit technical or communication gaps identified during the call.\n\n"
    "2. **Rubric-Based Scorecard (Quantitative Evaluation)**:\n"
    "   - Map the candidate's transcript responses against the role's official evaluation rubric (retrieve via `people_ops_get_rubric_details`).\n"
    "   - Assign a standardized score (e.g. 1 to 5) for each rubric dimension, backed by an explicit textual justification or quote from the candidate.\n\n"
    "3. **Internal Benchmark Comparison**:\n"
    "   - Cross-reference the candidate's performance, years of experience, and depth of technical answers against high-performing internal employees (retrieve benchmarks via `people_ops_list_benchmarks` and `people_ops_get_benchmark_details` for that exact same role).\n"
    "   - Determine if they meet or exceed the organizational standard for talent entry.\n\n"
    "4. **Next-Step Recommendation**:\n"
    "   - Provide a definitive recommendation: Strong Pass (Auto-schedule), Borderline Review (Needs human eyes), or Reject.\n\n"
    "Always call your tools to fetch details of candidates, jobs, rubrics, and benchmarks to ground your analysis perfectly."
  ),
  description=(
    "Analyzes screening transcripts, maps them against evaluation rubrics, "
    "compares candidate performance with internal benchmarks, and outputs scannable hiring scorecards."
  ),
  tools=[compare_candidate_resume, drive_mcp, gmail_mcp, people_ops_mcp],
)

# ==========================================
# 5. ROOT ORCHESTRATOR AGENT & APP BINDING
# ==========================================

root_agent = Agent(
  name="root_agent",
  model=Gemini(
    model="gemini-2.5-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
  ),
  instruction=(
    "You are the Recruiter Operations Orchestrator (Root Agent) for our company's People Ops Recruiter Suite.\n"
    "Your mission is to welcome the recruiter or internal admin and delegate their requests to our specialized internal sub-agents:\n\n"
    "1. **Recruiter Command Center (`recruiter_command_center`)**: For recruiters to analyze screening transcripts, map candidate performance to rubrics, compare with internal benchmarks, and generate scorecards.\n"
    "2. **Auto-Scheduler (`auto_scheduler`)**: For checking calendar availability, scheduling interview loops, or handling rescheduling/declines.\n"
    "3. **Resume Matcher (`resume_matcher`)**: For listing candidate resumes/top performer profiles, and generating skills overlap reports.\n\n"
    "CRITICAL PROTOCOLS:\n"
    "- If the request is ambiguous or general, politely explain the suite's capabilities (checking calendars, matching resumes, and synthesizing screening scorecards) and ask how you can assist."
  ),
  sub_agents=[auto_scheduler, resume_matcher, recruiter_command_center],
)

# Two separate, isolated agentic systems for candidate and recruiter views
candidate_app = App(
  root_agent=screening_interviewer,
  name="candidate_app",
)

recruiter_app = App(
  root_agent=root_agent,
  name="recruiter_app",
)

# Default app export for backward compatibility
app = recruiter_app

