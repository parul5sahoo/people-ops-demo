import os
import sys

# Appending the path to the google-agents-cli library
sys.path.append("/Users/parulsahoo/.local/share/uv/tools/google-agents-cli/lib/python3.14/site-packages")

from google.agents.cli.publish.cmd_publish import register_agent

def main():
    agent_runtime_id = "projects/526827734705/locations/us-east1/reasoningEngines/2834347462360039424"
    project_id = "ce-testing-465204"
    
    display_name = "People Ops Agent Suite"
    description = (
        "People Operations Orchestrator: manages candidate profiles, rubrics, "
        "and interactive first-round screening interviews."
    )
    tool_description = "Handles HR, interview rubrics, and candidate screening."
    
    apps = [
        "projects/526827734705/locations/global/collections/default_collection/engines/codelab_1779178568552",
        "projects/526827734705/locations/global/collections/default_collection/engines/my-test-agentspace-env_1756186718461",
        "projects/526827734705/locations/global/collections/default_collection/engines/sre-agent"
    ]
    
    for app in apps:
        print(f"\nRegistering agent to: {app}...")
        try:
            res = register_agent(
                agent_runtime_id=agent_runtime_id,
                gemini_enterprise_app_id=app,
                display_name=display_name,
                description=description,
                tool_description=tool_description,
                project_id=project_id,
                authorization_id=None
            )
            print(f"✅ Successfully registered! Result: {res.get('name')}")
        except Exception as e:
            print(f"❌ Registration failed for {app}: {e}")

if __name__ == "__main__":
    main()
