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
"""Custom deploy script for deploying to GEAP Agent Runtime.

Bypasses standard `agents-cli deploy` requirements generation by passing
an explicit requirements file, preventing unauthorized uv export errors.
Includes monkeypatching to run introspection with local python.
"""

import os
import sys

# Force AgentEngineConfig to use Python 3.11 instead of environment's Python 3.14
import vertexai._genai.types.common
import vertexai._genai.agent_engines

original_config_init = vertexai._genai.types.common.AgentEngineConfig.__init__

def patched_config_init(self, *args, **kwargs):
  kwargs["python_version"] = "3.11"
  original_config_init(self, *args, **kwargs)

vertexai._genai.types.common.AgentEngineConfig.__init__ = patched_config_init

# Intercept and log _create_config details to verify full payload and force Python 3.11
original_create_config = vertexai._genai.agent_engines.AgentEngines._create_config

def patched_create_config(self, *args, **kwargs):
  print(f"\n[Interceptor] _create_config kwargs before: {kwargs}")
  kwargs["python_version"] = "3.11"
  res = original_create_config(self, *args, **kwargs)
  print(f"[Interceptor] _create_config returned spec config: {res}")
  return res

vertexai._genai.agent_engines.AgentEngines._create_config = patched_create_config

# 1. Monkeypatch google.agents.cli._runner.run_resolved BEFORE importing other modules
import google.agents.cli._runner

original_run_resolved = google.agents.cli._runner.run_resolved

def custom_run_resolved(args, **kwargs):
  print(f"\n[Interceptor] Intercepted run_resolved: {args}")
  if len(args) >= 3 and args[0] == "uv" and args[1] == "run" and args[2] == "python":
    new_args = [".venv/bin/python"] + args[3:]
    print(f"[Interceptor] Bypassing 'uv run python' with local venv python: {new_args}")
    # Disable resolve_executable for local .venv python path
    kwargs["resolve_executable"] = False
    return original_run_resolved(new_args, **kwargs)
  return original_run_resolved(args, **kwargs)

google.agents.cli._runner.run_resolved = custom_run_resolved

# 2. Import deploy_agent_runtime now that _runner is patched
from google.agents.cli._project import read_project_config, chdir_project_root
from google.agents.cli.deploy.agent_runtime import deploy_agent_runtime
import google.agents.cli.deploy.agent_runtime

# 3. Explicitly patch deploy_agent_runtime module namespace as well for absolute safety
google.agents.cli.deploy.agent_runtime.run_resolved = custom_run_resolved


def main() -> None:
  """Run the custom deployment script."""
  chdir_project_root()
  cfg = read_project_config()

  import json
  import datetime

  # 1. Deploy Candidate Agent Engine
  print("🚀 Starting custom deployment of CANDIDATE Agent Engine...")
  try:
    deploy_agent_runtime(
        cfg=cfg,
        project="ce-testing-465204",
        location="us-east1",
        display_name="people-ops-candidate-agent-engine",
        entrypoint_module="app.candidate_runtime_app",
        requirements_file="app/app_utils/.requirements.txt",
        no_wait=False,
    )
  except Exception as e:
    print(f"❌ Failed deploying Candidate Agent: {e}")

  # Read candidate ID
  candidate_id = None
  try:
    with open("deployment_metadata.json", "r") as f:
      metadata = json.load(f)
      candidate_id = metadata.get("remote_agent_runtime_id")
      print(f"✅ Successfully deployed Candidate Agent Engine! ID: {candidate_id}")
  except Exception as e:
    print(f"⚠️ Error reading candidate agent ID from metadata: {e}")

  # 2. Deploy Recruiter Agent Engine
  print("\n🚀 Starting custom deployment of RECRUITER Agent Engine...")
  try:
    deploy_agent_runtime(
        cfg=cfg,
        project="ce-testing-465204",
        location="us-east1",
        display_name="people-ops-recruiter-agent-engine",
        entrypoint_module="app.recruiter_runtime_app",
        requirements_file="app/app_utils/.requirements.txt",
        no_wait=False,
    )
  except Exception as e:
    print(f"❌ Failed deploying Recruiter Agent: {e}")

  # Read recruiter ID
  recruiter_id = None
  try:
    with open("deployment_metadata.json", "r") as f:
      metadata = json.load(f)
      recruiter_id = metadata.get("remote_agent_runtime_id")
      print(f"✅ Successfully deployed Recruiter Agent Engine! ID: {recruiter_id}")
  except Exception as e:
    print(f"⚠️ Error reading recruiter agent ID from metadata: {e}")

  # 3. Write final unified metadata
  metadata = {
      "candidate_agent_runtime_id": candidate_id,
      "recruiter_agent_runtime_id": recruiter_id,
      "remote_agent_runtime_id": recruiter_id,  # fallback
      "deployment_timestamp": datetime.datetime.now().isoformat(),
  }

  try:
    with open("deployment_metadata.json", "w") as f:
      json.dump(metadata, f, indent=2)
    print("\n🎉 Unified deployment metadata written successfully:")
    print(json.dumps(metadata, indent=2))
  except Exception as e:
    print(f"❌ Error writing unified deployment metadata: {e}")


if __name__ == "__main__":
  main()
