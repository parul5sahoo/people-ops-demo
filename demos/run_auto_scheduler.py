import asyncio
import sys
import os

# Ensure the project root is in the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import config to initialize the GEMINI_API_KEY environment variable
import config

from src.utils.workspace_client import WorkspaceClient
from src.agents.auto_scheduler import AutoSchedulerAgent


async def main():
    print("=" * 60)
    print("DEMO: People Ops Auto-Scheduling & Reactive Rescheduling")
    print("=" * 60)
    
    # 1. Initialize our stateful workspace and the AutoScheduler agent
    workspace = WorkspaceClient()
    scheduler = AutoSchedulerAgent(workspace)
    
    # Use Case 1: Shortlisted candidate scheduling an interview
    print("\n>>> Scenario A: Candidate 'Jane Smith' is shortlisted for Senior Frontend Engineer.")
    print(">>> Goal: Automatically fetch 'tech-interviewer@company.com' availability and book a slot.")
    
    command_schedule = (
        "Candidate Jane Smith (jane.smith@gmail.com) has just been shortlisted for Senior Frontend Engineer. "
        "Please look up available slots for tech-interviewer@company.com, select the first available slot, "
        "book it on the calendar, and send her a Gmail invitation."
    )
    
    print(f"\n[User Request] {command_schedule}\n")
    print("... Agent is thinking & executing tools ...\n")
    
    result_a = await scheduler.coordinate_scheduling(command_schedule)
    
    print("\n" + "=" * 25 + " AGENT RESPONSE " + "=" * 25)
    print(result_a)
    print("=" * 66 + "\n")
    
    # Print the current calendar meetings inside the Workspace
    print(">>> VERIFICATION: Current Scheduled Calendar Meetings:")
    meetings = workspace.get_scheduled_meetings()
    for m in meetings:
        print(f"    - Event ID: {m['id']} | Interviewer: {m['interviewer']} | Candidate: {m['candidate_name']} | Time: {m['start']} to {m['end']}")
        
    print("\n" + "-" * 60)
    
    # Use Case 2: Candidate declines the scheduled slot and requires rescheduling
    print("\n>>> Scenario B: Candidate Jane Smith replies to the Gmail thread declining the slot.")
    print(">>> Goal: Detect the decline, fetch alternative slots, and proactively offer reschedule options.")
    
    decline_command = (
        "Candidate Jane Smith just sent a decline email back regarding the slot at 2026-06-17T09:00:00. "
        "Please trigger the reschedule tool to cancel that slot, fetch new available times for tech-interviewer@company.com, "
        "and send Jane the top three alternate times via email so we don't lose momentum."
    )
    
    print(f"\n[Trigger Event] {decline_command}\n")
    print("... Agent is thinking & executing tools ...\n")
    
    result_b = await scheduler.coordinate_scheduling(decline_command)
    
    print("\n" + "=" * 25 + " AGENT RESPONSE " + "=" * 25)
    print(result_b)
    print("=" * 66 + "\n")

    print(">>> VERIFICATION: Outbound Emails Sent in Gmail Sent Folder:")
    emails = workspace.get_sent_emails()
    for idx, email in enumerate(emails, 1):
        print(f"    {idx}. To: {email['to']} | Subject: {email['subject']}")
        
    print("\n" + "=" * 60)
    print("Auto-Scheduling Demo Finished Successfully!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
