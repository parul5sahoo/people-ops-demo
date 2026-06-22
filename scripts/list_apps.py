import sys
sys.path.append("/Users/parulsahoo/.local/share/uv/tools/google-agents-cli/lib/python3.14/site-packages")

from google.agents.cli.publish.cmd_publish import list_gemini_enterprise_apps

def main():
    project_number = "526827734705"
    print(f"Listing Gemini Enterprise apps for project number: {project_number}")
    for location in ["global", "us", "eu"]:
        print(f"Checking location: {location}...")
        apps = list_gemini_enterprise_apps(project_number, location)
        if apps:
            print(f"Found apps in {location}: {apps}")
        else:
            print(f"No apps found in {location}")

if __name__ == "__main__":
    main()
