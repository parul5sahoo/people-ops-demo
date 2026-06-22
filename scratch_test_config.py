import sys
sys.path.append("/Users/parulsahoo/.local/share/uv/tools/google-agents-cli/lib/python3.14/site-packages")
from google.agents.cli._project import read_project_config
import json

cfg = read_project_config()
print("PROJECT CONFIG KEYS:")
for k in dir(cfg):
    if not k.startswith("_"):
        try:
            print(f"  {k}: {getattr(cfg, k)}")
        except Exception as e:
            print(f"  {k}: ERROR: {e}")
