import asyncio
import sys
import os

# Ensure the project root is in the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import config to initialize the GEMINI_API_KEY environment variable
import config

from src.agents.resume_matcher import ResumeMatcherAgent


def main():
    print("=" * 60)
    print("DEMO: RAG-Grounded Candidate Resume Skill Matcher")
    print("=" * 60)
    
    # Paths to mock inputs
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    
    resume_jane = os.path.join(project_root, "data", "resumes", "resume_jane_smith.txt")
    profile_sarah = os.path.join(project_root, "data", "profiles", "profile_sarah_connor.txt")
    
    resume_john = os.path.join(project_root, "data", "resumes", "resume_john_doe.txt")
    profile_alan = os.path.join(project_root, "data", "profiles", "profile_alan_turing.txt")
    
    # Initialize the matcher agent
    matcher = ResumeMatcherAgent()
    
    # Run Match 1: Jane Smith (Frontend Candidate) against Sarah Connor (Frontend Top Performer)
    print("\n>>> MATCH 1: Comparing Candidate 'Jane Smith' with 'Sarah Connor' (Senior Frontend Top Performer)...")
    report_jane = matcher.match_resume_with_top_performers(resume_jane, profile_sarah)
    
    print("\n" + "=" * 25 + " MATCH REPORT (JANE SMITH) " + "=" * 25)
    print(report_jane)
    print("=" * 77 + "\n")
    
    # Save Report 1
    report_path_jane = os.path.join(project_root, "data", "comparison_report_jane_smith.md")
    with open(report_path_jane, "w", encoding="utf-8") as f:
        f.write(report_jane)
    print(f"--> Saved evaluation report to: {report_path_jane}")
    
    print("-" * 60)
    
    # Run Match 2: John Doe (Data Candidate) against Alan Turing (Data Top Performer)
    print("\n>>> MATCH 2: Comparing Candidate 'John Doe' with 'Alan Turing' (Lead Data Top Performer)...")
    report_john = matcher.match_resume_with_top_performers(resume_john, profile_alan)
    
    print("\n" + "=" * 25 + " MATCH REPORT (JOHN DOE) " + "=" * 25)
    print(report_john)
    print("=" * 75 + "\n")
    
    # Save Report 2
    report_path_john = os.path.join(project_root, "data", "comparison_report_john_doe.md")
    with open(report_path_john, "w", encoding="utf-8") as f:
        f.write(report_john)
    print(f"--> Saved evaluation report to: {report_path_john}")
    
    print("\n" + "=" * 60)
    print("Resume Skill Matcher Demo Finished Successfully!")
    print("=" * 60)

if __name__ == "__main__":
    main()
