import datetime
from typing import Dict, List, Any

class WorkspaceClient:
    """Mockable Google Workspace driver for Gmail and Calendar integration.
    
    Provides interfaces to view availability, schedule calls, draft, and send emails.
    Includes stateful simulation fallback to run seamlessly in any local environment.
    """
    
    def __init__(self):
        # Stateful simulations
        self._interviewer_calendars: Dict[str, List[Dict[str, str]]] = {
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
        }
        self._scheduled_meetings: List[Dict[str, Any]] = []
        self._sent_emails: List[Dict[str, str]] = []

    def get_interviewer_availability(self, interviewer_email: str) -> List[Dict[str, str]]:
        """Returns the listed free slots for an interviewer."""
        print(f"[Workspace API] Querying Calendar availability for '{interviewer_email}'...")
        return self._interviewer_calendars.get(interviewer_email, [])

    def schedule_meeting(self, interviewer: str, candidate_email: str, candidate_name: str, start_time: str, end_time: str) -> Dict[str, Any]:
        """Schedules a calendar event between an interviewer and a candidate."""
        print(f"[Workspace API] Creating Calendar Event hold: '{candidate_name} <> {interviewer}' from {start_time} to {end_time}...")
        event = {
            "id": f"evt_{len(self._scheduled_meetings) + 1000}",
            "interviewer": interviewer,
            "candidate_email": candidate_email,
            "candidate_name": candidate_name,
            "start": start_time,
            "end": end_time,
            "status": "confirmed"
        }
        self._scheduled_meetings.append(event)
        
        # Remove scheduled slot from free times
        if interviewer in self._interviewer_calendars:
            slots = self._interviewer_calendars[interviewer]
            self._interviewer_calendars[interviewer] = [s for f, s in enumerate(slots) if s["start"] != start_time]
            
        return event

    def send_email(self, to_email: str, subject: str, body: str) -> Dict[str, str]:
        """Simulates drafting and sending an outbound email via Gmail."""
        print(f"[Workspace API] Sending Email to '{to_email}' | Subject: '{subject}'")
        print("-" * 50)
        print(body.strip())
        print("-" * 50)
        email_record = {
            "to": to_email,
            "subject": subject,
            "body": body,
            "timestamp": datetime.datetime.now().isoformat()
        }
        self._sent_emails.append(email_record)
        return email_record

    def get_sent_emails(self) -> List[Dict[str, str]]:
        """Returns list of sent email records."""
        return self._sent_emails

    def get_scheduled_meetings(self) -> List[Dict[str, Any]]:
        """Returns list of scheduled meetings."""
        return self._scheduled_meetings
