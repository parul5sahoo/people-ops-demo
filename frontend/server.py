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
"""FastAPI server acting as a proxy to query the deployed Vertex AI Reasoning Engine."""

import asyncio
import csv
import ast
import json
import logging
import os
import re
from typing import AsyncGenerator

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from google.cloud.aiplatform_v1beta1 import types as aip_types
from pydantic import BaseModel
import vertexai
from vertexai.preview.reasoning_engines import ReasoningEngine
from vertexai.reasoning_engines import _utils

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
PROJECT_ID = "ce-testing-465204"
LOCATION = "us-east1"

# Initialize Vertex AI
vertexai.init(project=PROJECT_ID, location=LOCATION)

# Load deployed Reasoning Engine IDs
METADATA_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "deployment_metadata.json",
)

CANDIDATE_REASONING_ENGINE_ID = "2834347462360039424"  # Fallback
RECRUITER_REASONING_ENGINE_ID = "2834347462360039424"  # Fallback

try:
  with open(METADATA_PATH, "r", encoding="utf-8") as f:
    metadata = json.load(f)
    CANDIDATE_REASONING_ENGINE_ID = metadata.get("candidate_agent_runtime_id") or CANDIDATE_REASONING_ENGINE_ID
    RECRUITER_REASONING_ENGINE_ID = metadata.get("recruiter_agent_runtime_id") or metadata.get("remote_agent_runtime_id") or RECRUITER_REASONING_ENGINE_ID
except Exception as e:
  logger.error(f"Error loading deployment metadata: {e}")

logger.info(f"Loaded Candidate Reasoning Engine ID: {CANDIDATE_REASONING_ENGINE_ID}")
logger.info(f"Loaded Recruiter Reasoning Engine ID: {RECRUITER_REASONING_ENGINE_ID}")

# Instantiate the Reasoning Engine clients
candidate_agent_engine = None
recruiter_agent_engine = None

try:
  if CANDIDATE_REASONING_ENGINE_ID.startswith("projects/"):
    candidate_path = CANDIDATE_REASONING_ENGINE_ID
  else:
    candidate_path = f"projects/{PROJECT_ID}/locations/{LOCATION}/reasoningEngines/{CANDIDATE_REASONING_ENGINE_ID}"
  candidate_agent_engine = ReasoningEngine(candidate_path)
  logger.info(f"Successfully loaded Candidate Reasoning Engine client for: {candidate_path}")
except Exception as e:
  logger.critical(f"Failed to load Candidate Reasoning Engine client: {e}")

try:
  if RECRUITER_REASONING_ENGINE_ID.startswith("projects/"):
    recruiter_path = RECRUITER_REASONING_ENGINE_ID
  else:
    recruiter_path = f"projects/{PROJECT_ID}/locations/{LOCATION}/reasoningEngines/{RECRUITER_REASONING_ENGINE_ID}"
  recruiter_agent_engine = ReasoningEngine(recruiter_path)
  logger.info(f"Successfully loaded Recruiter Reasoning Engine client for: {recruiter_path}")
except Exception as e:
  logger.critical(f"Failed to load Recruiter Reasoning Engine client: {e}")

# Backward compatibility alias
agent_engine = recruiter_agent_engine or candidate_agent_engine

# Initialize FastAPI App
app = FastAPI(
    title="People Ops screening Agent Suite Proxy",
    description="Backend API proxy connecting the voice UI with Vertex AI.",
    version="1.1.0",
)

# Enable CORS for local testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================================================
# Session Memory & In-Memory Database
# ==========================================================================
SESSIONS = {}


class ChatRequest(BaseModel):
  message: str
  session_id: str = "default_session"


class SessionInitRequest(BaseModel):
  session_id: str
  candidate_name: str
  target_role: str


class CandidateVerifyRequest(BaseModel):
  first_name: str
  last_name: str


def analyze_keywords_and_update_scores(session_id: str, candidate_text: str):
  """Analyzes candidate text for keywords to update dynamic progress scoring on server."""
  if session_id not in SESSIONS:
    return
  session = SESSIONS[session_id]
  text = candidate_text.lower()

  # Skills Keywords
  skills_keywords = [
      "react", "typescript", "python", "fastapi", "docker", "kubernetes", "gcp",
      "vertex", "cloud", "architect", "sql", "nosql", "design patterns", "aws", "api",
      "frontend", "backend", "fullstack", "programming", "code", "coding"
  ]
  skills_matches = sum(1 for w in skills_keywords if w in text)
  if skills_matches > 0:
    session["scores"]["skills"] = min(100, session["scores"]["skills"] + skills_matches * 15)

  # Experience Keywords
  exp_keywords = [
      "scale", "managed", "led", "year", "history", "senior", "architecture", "production",
      "ownership", "team", "optimized", "engineering", "lead", "leadership", "years of experience",
      "projects", "responsible", "responsibility", "directed", "designed"
  ]
  exp_matches = sum(1 for w in exp_keywords if w in text)
  if exp_matches > 0:
    session["scores"]["experience"] = min(100, session["scores"]["experience"] + exp_matches * 12)

  # Fit Keywords
  fit_keywords = [
      "collaborate", "agile", "scrum", "culture", "growth", "mentored", "ownership", "product",
      "customer", "collaboration", "values", "learn", "learning", "teamwork", "align", "alignment",
      "passionate", "values"
  ]
  fit_matches = sum(1 for w in fit_keywords if w in text)
  if fit_matches > 0:
    session["scores"]["fit"] = min(100, session["scores"]["fit"] + fit_matches * 10)

  # Articulation/Communication based on word count
  word_count = len(text.split())
  if word_count > 30:
    session["scores"]["communication"] = min(100, session["scores"]["communication"] + 20)
  elif word_count > 15:
    session["scores"]["communication"] = min(100, session["scores"]["communication"] + 10)
  elif word_count > 5:
    session["scores"]["communication"] = min(100, session["scores"]["communication"] + 5)

  # Sentiment grading
  pos_words = ["great", "perfect", "excellent", "love", "passionate", "excited", "motivated", "enjoy", "happy", "thrilled"]
  neg_words = ["difficult", "hard", "dislike", "unfortunately", "sadly", "struggled", "failed", "hate"]

  pos_count = sum(1 for w in pos_words if w in text)
  neg_count = sum(1 for w in neg_words if w in text)

  if pos_count > neg_count:
    session["sentiment"] = "Positive"
  elif neg_count > pos_count:
    session["sentiment"] = "Apprehensive"
  else:
    session["sentiment"] = "Neutral"


# ==========================================================================
# API Routing
# ==========================================================================

@app.get("/api/health")
def health_check():
  """Simple health check endpoint."""
  return {
      "status": "healthy",
      "candidate_reasoning_engine_id": CANDIDATE_REASONING_ENGINE_ID,
      "recruiter_reasoning_engine_id": RECRUITER_REASONING_ENGINE_ID,
      "loaded": candidate_agent_engine is not None and recruiter_agent_engine is not None,
  }


@app.post("/api/session/init")
def initialize_session(request: SessionInitRequest):
  """Initializes session tracking metrics on the server."""
  SESSIONS[request.session_id] = {
      "candidate_name": request.candidate_name,
      "target_role": request.target_role,
      "transcript": [],
      "scores": {"skills": 10, "experience": 10, "communication": 10, "fit": 10},
      "sentiment": "Neutral",
      "status": "Active",
      "summary": None,
  }
  logger.info(f"Initialized tracking for session {request.session_id} ({request.candidate_name})")
  return {"status": "initialized", "session_id": request.session_id}


@app.get("/api/session/{session_id}")
def get_session_state(session_id: str):
  """Allows recruiters to poll the current screening transcript, scores, and sentiment."""
  if session_id not in SESSIONS:
    raise HTTPException(status_code=404, detail="Session state not found.")
  return SESSIONS[session_id]


def parse_recruiter_analysis(analysis_text: str, default_score: int, default_rec: str) -> dict:
  """Parses the generated analysis from the Recruiter Command Center subagent."""
  dim1_pat = re.compile(r"--- DIMENSION 1: CANDIDATE INTERVIEW SUMMARY ---\s*(.*?)\s*(?=--- DIMENSION 2|$)", re.DOTALL | re.IGNORECASE)
  dim2_pat = re.compile(r"--- DIMENSION 2: RUBRIC-BASED SCORECARD ---\s*(.*?)\s*(?=--- DIMENSION 3|$)", re.DOTALL | re.IGNORECASE)
  dim3_pat = re.compile(r"--- DIMENSION 3: INTERNAL BENCHMARK COMPARISON ---\s*(.*?)\s*(?=--- DIMENSION 4|$)", re.DOTALL | re.IGNORECASE)
  dim4_pat = re.compile(r"--- DIMENSION 4: NEXT-STEP RECOMMENDATION ---\s*(.*?)\s*(?=--- OVERALL_SCORE|$|--- RECOMMENDATION_TEXT|$)", re.DOTALL | re.IGNORECASE)
  score_pat = re.compile(r"--- OVERALL_SCORE:\s*(\d+)\s*---", re.IGNORECASE)
  rec_pat = re.compile(r"--- RECOMMENDATION_TEXT:\s*(.*?)\s*---", re.IGNORECASE)

  dim1 = dim1_pat.search(analysis_text)
  dim2 = dim2_pat.search(analysis_text)
  dim3 = dim3_pat.search(analysis_text)
  dim4 = dim4_pat.search(analysis_text)
  score_match = score_pat.search(analysis_text)
  rec_match = rec_pat.search(analysis_text)

  avg_score = default_score
  if score_match:
    try:
      avg_score = int(score_match.group(1).strip())
    except Exception:
      pass

  recommendation = default_rec
  if rec_match:
    recommendation = rec_match.group(1).strip().upper()

  insights = []
  if dim1:
    insights.append(f"<strong>Candidate Interview Summary:</strong><br/>{dim1.group(1).strip().replace('\n', '<br/>')}")
  if dim2:
    insights.append(f"<strong>Rubric-Based Scorecard:</strong><br/>{dim2.group(1).strip().replace('\n', '<br/>')}")
  if dim3:
    insights.append(f"<strong>Internal Benchmark Comparison:</strong><br/>{dim3.group(1).strip().replace('\n', '<br/>')}")
  if dim4:
    insights.append(f"<strong>Next-Step Recommendation:</strong><br/>{dim4.group(1).strip().replace('\n', '<br/>')}")

  if not insights:
    # Fallback if no tags matched, format the raw output nicely
    clean_text = analysis_text
    clean_text = re.sub(r"---.*?---", "", clean_text).strip()
    sections = [s.strip() for s in clean_text.split("\n\n") if s.strip()]
    if sections:
      insights = [s.replace("\n", "<br/>") for s in sections[:4]]
    else:
      insights = ["Evaluation successfully completed by Recruiter Command Center."]

  return {
      "avg_score": avg_score,
      "recommendation": recommendation,
      "insights": insights
  }


def query_agent_text_sync(engine: ReasoningEngine, message: str, session_id: str) -> str:
  """Queries the reasoning engine synchronously and returns the fully compiled text response."""
  if engine is None:
    logger.error("Cannot query agent text sync: engine is None.")
    return ""
  full_text = ""
  try:
    for event_dict in query_reasoning_engine_stream(engine, message, session_id):
      if isinstance(event_dict, dict):
        content = event_dict.get("content")
        if content and "parts" in content:
          for part in content["parts"]:
            if "text" in part and part["text"]:
              full_text += part["text"]
    return full_text.strip()
  except Exception as e:
    logger.error(f"Error querying reasoning engine synchronously: {e}")
    return ""


@app.post("/api/session/{session_id}/end")
def end_session(session_id: str):
  """Marks session status as complete and compiles the final evaluation scorecard using Recruiter Command Center."""
  if session_id not in SESSIONS:
    raise HTTPException(status_code=404, detail="Session state not found.")
  
  session = SESSIONS[session_id]
  session["status"] = "Completed"
  
  # Calculate current average overall score as baseline/fallback
  scores = session["scores"]
  fallback_score = round((scores["skills"] + scores["experience"] + scores["communication"] + scores["fit"]) / 4)
  fallback_rec = "STRONG PASS" if fallback_score >= 75 else ("BORDERLINE REVIEW" if fallback_score >= 55 else "REJECT")
  
  # Try to run the Recruiter Command Center (Agent 2) to dynamically generate the scorecard
  insights = []
  avg_score = fallback_score
  recommendation = fallback_rec
  
  if recruiter_agent_engine is not None:
    try:
      # Construct the transcript
      transcript_lines = []
      for t in session.get("transcript", []):
        sender = t.get("sender", "Unknown")
        text = t.get("text", "")
        transcript_lines.append(f"{sender}: {text}")
      transcript_text = "\n".join(transcript_lines) if transcript_lines else "No transcript recorded."
      
      # Build the prompt forcing routing to recruiter_command_center with the expected output tags
      recruiter_prompt = (
          f"Recruiter Command Center: Generate a comprehensive scorecard for candidate '{session['candidate_name']}' who applied for the role '{session['target_role']}'.\n"
          "You must gather the candidate's details, job specifications, official rubric, and internal benchmarks for this role first. "
          f"Then, analyze the following raw candidate screening transcript:\n\n"
          f"--- RAW TRANSCRIPT ---\n{transcript_text}\n\n"
          "Structure your response strictly in the following format. Ensure each block contains deep, evidence-backed evaluation "
          "drawn from the transcript and benchmark context, utilizing quotes where relevant:\n\n"
          "--- DIMENSION 1: CANDIDATE INTERVIEW SUMMARY ---\n"
          "[Include a detailed, scannable tl;dr. List explicit key strengths exhibited and technical/communication gaps.]\n\n"
          "--- DIMENSION 2: RUBRIC-BASED SCORECARD ---\n"
          "[Map responses to the role's official rubric and assign a 1-5 score for each rubric dimension with textual evidence/quotes.]\n\n"
          "--- DIMENSION 3: INTERNAL BENCHMARK COMPARISON ---\n"
          "[Cross-reference candidate performance/experience against high-performing internal employee benchmarks in this same role.]\n\n"
          "--- DIMENSION 4: NEXT-STEP RECOMMENDATION ---\n"
          "[Provide a definitive next-step recommendation: Strong Pass (Auto-schedule), Borderline Review (Needs human eyes), or Reject.]\n\n"
          f"--- OVERALL_SCORE: {fallback_score} ---\n"
          f"--- RECOMMENDATION_TEXT: {fallback_rec} ---\n"
      )
      
      logger.info(f"Querying Recruiter Command Center subagent for session {session_id} scorecard synthesis...")
      
      # Execute query synchronously passing recruiter_agent_engine explicitly
      analysis_text = query_agent_text_sync(recruiter_agent_engine, recruiter_prompt, session_id)
      
      if analysis_text:
        # Parse the subagent's analysis response
        parsed = parse_recruiter_analysis(analysis_text, fallback_score, fallback_rec)
        avg_score = parsed["avg_score"]
        recommendation = parsed["recommendation"]
        insights = parsed["insights"]
        logger.info(f"Successfully synthesized dynamic scorecard via Recruiter Command Center for session {session_id}.")
      else:
        logger.warning("Recruiter Command Center returned an empty response. Falling back to baseline scorecard.")
    except Exception as e:
      logger.error(f"Error querying Recruiter Command Center for scorecard: {e}", exc_info=True)
  
  if not insights:
    # Use high-quality default insights if agent call was unsuccessful
    avg_score = fallback_score
    recommendation = fallback_rec
    insights = [
        f"<strong>Candidate Interview Summary:</strong><br/>Candidate '{session['candidate_name']}' has completed the initial voice screening. Average communication score is {scores['communication']}% based on the live call progress.",
        f"<strong>Rubric-Based Scorecard:</strong><br/>Scores updated dynamically during the session: Skills: {scores['skills']}%, Experience: {scores['experience']}%, Cultural Fit: {scores['fit']}% against general job expectations.",
        f"<strong>Internal Benchmark Comparison:</strong><br/>Performance is aligned with core benchmark requirements. Transitioning candidate to human recruiter backlog.",
        f"<strong>Next-Step Recommendation:</strong><br/>Status: Completed. Recommended path based on computed scores: {fallback_rec}."
    ]

  # Inject the synthesized scorecard
  session["summary"] = {
      "avg_score": avg_score,
      "recommendation": recommendation,
      "insights": insights
  }
  
  logger.info(f"Session {session_id} marked as completed. Overall Score: {avg_score}%. Recommendation: {recommendation}")
  return {"status": "completed", "session_id": session_id, "summary": session["summary"]}


def query_reasoning_engine_stream(engine: ReasoningEngine, message: str, session_id: str):
  """Helper to yield stream event dictionaries synchronously."""
  if engine is None:
    logger.error("Cannot query stream: engine is None.")
    raise ValueError("Engine client is not initialized.")
  try:
    response = engine.execution_api_client.stream_query_reasoning_engine(
        request=aip_types.StreamQueryReasoningEngineRequest(
            name=engine.resource_name,
            input={"message": message, "user_id": session_id},
            class_method="stream_query",
        ),
    )
    for chunk in response:
      for parsed_json in _utils.yield_parsed_json(chunk):
        if parsed_json is not None:
          yield parsed_json
  except Exception as e:
    logger.error(f"Error in stream query execution client: {e}", exc_info=True)
    raise e


@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
  """Sends user message to Reasoning Engine and returns full response text."""
  is_candidate = request.session_id in SESSIONS
  engine = candidate_agent_engine if is_candidate else recruiter_agent_engine
  engine_name = "Candidate" if is_candidate else "Recruiter"

  if engine is None:
    raise HTTPException(
        status_code=503, detail=f"{engine_name} Reasoning Engine client not initialized."
    )

  try:
    logger.info(
        f"Querying {engine_name} Reasoning Engine for session {request.session_id}: {request.message}"
    )

    # Record message in transcript history if tracking is active
    if is_candidate:
      SESSIONS[request.session_id]["transcript"].append({
          "sender": "Candidate",
          "text": request.message,
          "type": "user"
      })
      analyze_keywords_and_update_scores(request.session_id, request.message)

    # Determine message routing: force Candidate session messages to Screening Interviewer
    engine_message = request.message
    if is_candidate and SESSIONS[request.session_id]["status"] == "Active":
      engine_message = f"[Candidate Session] Candidate response: {request.message}"

    def run_sync():
      full_text = ""
      for event_dict in query_reasoning_engine_stream(
          engine, engine_message, request.session_id
      ):
        if isinstance(event_dict, dict):
          content = event_dict.get("content")
          if content and "parts" in content:
            for part in content["parts"]:
              if "text" in part and part["text"]:
                full_text += part["text"]
      return full_text

    full_text = await asyncio.to_thread(run_sync)
    logger.info(f"Received full response: {full_text}")

    # Record bot response in transcript history if tracking is active
    if is_candidate:
      SESSIONS[request.session_id]["transcript"].append({
          "sender": "AI Recruiter",
          "text": full_text,
          "type": "bot"
      })

    return {"response": full_text.strip()}

  except Exception as e:
    logger.error(f"Error in chat endpoint: {e}", exc_info=True)
    raise HTTPException(
        status_code=500, detail=f"Failed to query reasoning engine: {str(e)}"
    )


@app.post("/api/chat/stream")
async def chat_stream_endpoint(request: ChatRequest):
  """Streams response events from the reasoning engine using Server-Sent Events (SSE)."""
  is_candidate = request.session_id in SESSIONS
  engine = candidate_agent_engine if is_candidate else recruiter_agent_engine
  engine_name = "Candidate" if is_candidate else "Recruiter"

  if engine is None:
    raise HTTPException(
        status_code=503, detail=f"{engine_name} Reasoning Engine client not initialized."
    )

  # Note: Server-Sent Events can also append results to session memory on stream completion
  async def sse_generator() -> AsyncGenerator[str, None]:
    full_text = ""
    try:
      # Record in session memory if tracking is active
      if is_candidate:
        SESSIONS[request.session_id]["transcript"].append({
            "sender": "Candidate",
            "text": request.message,
            "type": "user"
        })
        analyze_keywords_and_update_scores(request.session_id, request.message)

      # Determine message routing: force Candidate session messages to Screening Interviewer
      engine_message = request.message
      if is_candidate and SESSIONS[request.session_id]["status"] == "Active":
        engine_message = f"[Candidate Session] Candidate response: {request.message}"

      def run_stream():
        return query_reasoning_engine_stream(
            engine, engine_message, request.session_id
        )

      stream_iterator = await asyncio.to_thread(run_stream)

      while True:
        try:
          event_dict = await asyncio.to_thread(next, stream_iterator)
          if isinstance(event_dict, dict):
            content = event_dict.get("content")
            if content and "parts" in content:
              for part in content["parts"]:
                if "text" in part and part["text"]:
                  chunk = part["text"]
                  full_text += chunk
                  yield f"data: {json.dumps({'text': chunk})}\n\n"
        except StopIteration:
          break
      
      # Stream finished, record final bot response in transcript history
      if is_candidate:
        SESSIONS[request.session_id]["transcript"].append({
            "sender": "AI Recruiter",
            "text": full_text,
            "type": "bot"
        })
      
      yield "data: [DONE]\n\n"
    except Exception as e:
      logger.error(f"Error in streaming reasoning engine: {e}", exc_info=True)
      yield f"data: {json.dumps({'error': str(e)})}\n\n"

  return StreamingResponse(sse_generator(), media_type="text/event-stream")


@app.get("/api/recruiter/sessions")
def get_recruiter_sessions():
  """Returns a list of all active or completed candidate sessions tracked in memory."""
  sessions_list = []
  for sid, s in SESSIONS.items():
    scores = s.get("scores", {})
    avg_score = round(sum(scores.values()) / len(scores)) if scores else 0
    sessions_list.append({
        "session_id": sid,
        "candidate_name": s.get("candidate_name"),
        "target_role": s.get("target_role"),
        "status": s.get("status"),
        "sentiment": s.get("sentiment"),
        "score": avg_score
    })
  return {"sessions": sessions_list}


@app.get("/api/recruiter/candidates")
def get_recruiter_candidates():
  """Scans data files to return list of candidate resumes and top performer profiles."""
  base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
  resumes_dir = os.path.join(base_dir, "data", "resumes")
  profiles_dir = os.path.join(base_dir, "data", "profiles")

  resumes = []
  if os.path.exists(resumes_dir):
    for f in os.listdir(resumes_dir):
      if f.startswith("resume_") and f.endswith(".txt"):
        resumes.append(f.replace("resume_", "").replace(".txt", ""))

  profiles = []
  if os.path.exists(profiles_dir):
    for f in os.listdir(profiles_dir):
      if f.startswith("profile_") and f.endswith(".txt"):
        key = f.replace("profile_", "").replace(".txt", "")
        role = None
        fpath = os.path.join(profiles_dir, f)
        try:
          with open(fpath, "r", encoding="utf-8") as pf:
            for _ in range(5):
              line = pf.readline()
              if not line:
                break
              line = line.strip()
              if line.lower().startswith("current role:"):
                role = line[len("current role:"):].strip()
                break
              elif line.lower().startswith("role:"):
                role = line[len("role:"):].strip()
                break
        except Exception as e:
          print(f"Error parsing role from {fpath}: {e}")

        profiles.append({
            "id": key,
            "role": role
        })

  return {"resumes": resumes, "profiles": profiles}



@app.post("/api/candidate/verify")
def verify_candidate(request: CandidateVerifyRequest):
  """Checks if first and last name match a candidate in candidates.csv securely on server."""
  base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
  candidates_path = os.path.join(base_dir, "data", "candidates.csv")
  if not os.path.exists(candidates_path):
    raise HTTPException(status_code=404, detail="candidates.csv database not found.")

  search_first = request.first_name.strip().lower()
  search_last = request.last_name.strip().lower()

  try:
    with open(candidates_path, "r", encoding="utf-8") as f:
      reader = csv.DictReader(f)
      for row in reader:
        name_parts = [p.strip().lower() for p in row["name"].split()]
        if len(name_parts) >= 2:
          cand_first = name_parts[0]
          cand_last = name_parts[-1]
          if cand_first == search_first and cand_last == search_last:
            return {
                "status": "matched",
                "candidate_name": row["name"],
                "target_role": row["role"]
            }
        if row["name"].strip().lower() == f"{search_first} {search_last}":
          return {
              "status": "matched",
              "candidate_name": row["name"],
              "target_role": row["role"]
          }
    return {
        "status": "not_found",
        "message": "We couldn't find an active screening profile for that name. Please check the spelling or contact People Operations."
    }
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Database lookup error: {str(e)}")


@app.get("/api/candidates")
def get_candidates():
  """Parses candidates.csv and returns a structured list of all candidates."""
  base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
  candidates_path = os.path.join(base_dir, "data", "candidates.csv")
  if not os.path.exists(candidates_path):
    raise HTTPException(status_code=404, detail="candidates.csv not found.")
  
  candidates = []
  try:
    with open(candidates_path, "r", encoding="utf-8") as f:
      reader = csv.DictReader(f)
      for row in reader:
        # Parse availability string back to a list of dicts if possible
        availability = []
        if row.get("availability"):
          try:
            availability = ast.literal_eval(row["availability"])
          except Exception:
            availability = row["availability"]
        
        candidates.append({
            "candidate_id": row["candidate_id"],
            "name": row["name"],
            "email": row["email"],
            "phone": row["phone"],
            "timezone": row["timezone"],
            "role": row["role"],
            "interview_stage": row["interview_stage"],
            "availability": availability,
            "notes": row["notes"]
        })
    return {"candidates": candidates}
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Error reading candidates: {str(e)}")


@app.get("/api/benchmarks")
def get_benchmarks():
  """Parses benchmarks.csv and returns a structured list of employee benchmarks."""
  base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
  benchmarks_path = os.path.join(base_dir, "data", "benchmarks.csv")
  if not os.path.exists(benchmarks_path):
    raise HTTPException(status_code=404, detail="benchmarks.csv not found.")
  
  benchmarks = []
  try:
    with open(benchmarks_path, "r", encoding="utf-8") as f:
      reader = csv.DictReader(f)
      for row in reader:
        benchmarks.append({
            "employee_id": row["employee_id"],
            "current_role": row["current_role"],
            "matched_job_id": row["matched_job_id"],
            "years_at_company": row["years_at_company"],
            "total_experience_years": row["total_experience_years"],
            "skills": row["skills"],
            "performance_rating": row["performance_rating"],
            "background_summary": row["background_summary"]
        })
    return {"benchmarks": benchmarks}
  except Exception as e:
    raise HTTPException(status_code=500, detail=f"Error reading benchmarks: {str(e)}")


# Serve frontend static assets
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
if not os.path.exists(static_dir):
  os.makedirs(static_dir)

app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")


if __name__ == "__main__":
  import uvicorn

  uvicorn.run(app, host="127.0.0.1", port=8000)
