import os
from google import genai
from google.genai import types
from src.utils.workspace_client import WorkspaceClient

class AutoSchedulerAgent:
    """Agent that automates interview scheduling and proactive rescheduling using the official Google GenAI SDK."""
    
    def __init__(self, workspace_client: WorkspaceClient):
        self._workspace = workspace_client
        # Initialize standard GenAI Client
        self._client = genai.Client()

    def _get_tools_map(self):
        # Define local functions that map to tools
        
        def get_available_slots(interviewer_email: str) -> str:
            """Gets all available free slots for a specific interviewer from their calendar.
            
            Args:
                interviewer_email: The email address of the interviewer.
            """
            slots = self._workspace.get_interviewer_availability(interviewer_email)
            if not slots:
                return f"No available slots found for {interviewer_email}."
            
            slots_str = "\n".join([f"- Start: {s['start']} | End: {s['end']}" for s in slots])
            return f"Available free slots for {interviewer_email}:\n{slots_str}"

        def schedule_interview_slot(interviewer_email: str, candidate_name: str, candidate_email: str, start_time: str, end_time: str) -> str:
            """Schedules an interview between the candidate and the interviewer.
            
            Also automatically triggers a Gmail invitation to the candidate.
            
            Args:
                interviewer_email: The email of the interviewer.
                candidate_name: Full name of the candidate.
                candidate_email: Email address of the candidate.
                start_time: ISO start time of the meeting, e.g., '2026-06-17T09:00:00'.
                end_time: ISO end time of the meeting, e.g., '2026-06-17T10:00:00'.
            """
            meeting = self._workspace.schedule_meeting(
                interviewer=interviewer_email,
                candidate_email=candidate_email,
                candidate_name=candidate_name,
                start_time=start_time,
                end_time=end_time
            )
            
            subject = f"Interview Invitation: {candidate_name} <> Company Team"
            body = (
                f"Hi {candidate_name},\n\n"
                f"We are excited to invite you for an interview with {interviewer_email}.\n"
                f"The meeting is scheduled on:\n"
                f"Date & Time: {start_time} to {end_time}\n\n"
                f"Please let us know if you have any questions.\n\n"
                f"Best regards,\nPeople Operations Team"
            )
            self._workspace.send_email(to_email=candidate_email, subject=subject, body=body)
            
            return f"Successfully scheduled interview! Calendar Hold ID: {meeting['id']}. Confirmation email sent."

        def handle_decline_and_reschedule(interviewer_email: str, candidate_name: str, candidate_email: str, original_slot: str) -> str:
            """Handles an interview decline by offering alternative slots and rescheduling.
            
            Call this whenever a candidate or interviewer declines a slot. It will search
            for replacement times and send a reschedule email.
            
            Args:
                interviewer_email: The interviewer's email address.
                candidate_name: Full name of the candidate.
                candidate_email: Email address of the candidate.
                original_slot: The start time of the slot that was declined.
            """
            # Retrieve remaining slots
            slots = self._workspace.get_interviewer_availability(interviewer_email)
            if not slots:
                return f"No alternate slots are currently available for {interviewer_email}."
            
            # Format alternates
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
            self._workspace.send_email(to_email=candidate_email, subject=subject, body=body)
            
            return f"Decline handled. Alternatives sent to {candidate_email}:\n{slots_str}"

        return {
            "get_available_slots": get_available_slots,
            "schedule_interview_slot": schedule_interview_slot,
            "handle_decline_and_reschedule": handle_decline_and_reschedule
        }

    async def coordinate_scheduling(self, user_command: str) -> str:
        """Sends scheduling command to the agent and returns its execution summary."""
        tools_map = self._get_tools_map()
        
        # Configure standard tools
        config = types.GenerateContentConfig(
            tools=list(tools_map.values()),
            system_instruction=(
                "You are an elite People Operations Auto-Scheduling Agent. "
                "Your objective is to coordinate interview schedules, resolve conflicts, and "
                "proactively handle rescheduling when candidates or interviewers decline a slot. "
                "Always call your tools to query interviewer availability and schedule/reschedule "
                "events. Respond to the user with a polite, clear, and professional description "
                "of what actions you have executed."
            ),
            temperature=0.0
        )
        
        # We run a standard, highly robust function calling execution loop
        print("[Agent Avery] Directing request to Gemini...")
        
        messages = [types.Content(role="user", parts=[types.Part.from_text(text=user_command)])]
        
        while True:
            response = self._client.models.generate_content(
                model="gemini-2.5-flash",
                contents=messages,
                config=config
            )
            
            # Append the model's response to messages
            messages.append(response.candidates[0].content)
            
            # Check if the model requested function calls
            function_calls = response.function_calls
            if not function_calls:
                return response.text
                
            tool_responses_parts = []
            for call in function_calls:
                func_name = call.name
                func_args = call.args
                print(f"[Agent Avery] Model requested tool execution: '{func_name}' with args {func_args}")
                
                # Execute the corresponding tool
                if func_name in tools_map:
                    try:
                        result = tools_map[func_name](**func_args)
                        print(f"--> Tool result: {result}")
                        tool_responses_parts.append(
                            types.Part.from_function_response(
                                name=func_name,
                                response={"result": result}
                            )
                        )
                    except Exception as e:
                        print(f"--> Tool error: {e}")
                        tool_responses_parts.append(
                            types.Part.from_function_response(
                                name=func_name,
                                response={"error": str(e)}
                            )
                        )
                else:
                    tool_responses_parts.append(
                        types.Part.from_function_response(
                            name=func_name,
                            response={"error": f"Tool '{func_name}' is not registered."}
                        )
                    )
                    
            # Send the tool execution results back to the model
            messages.append(types.Content(role="tool", parts=tool_responses_parts))
