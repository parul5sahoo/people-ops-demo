import os
from google import genai
from google.genai import types

# Define structured questions for the interview
INTERVIEW_QUESTIONS = [
    "Could you please introduce yourself and walk me through your technical skills and work experience relevant to this role?",
    "Tell me about a particularly challenging technical problem you solved. What was your approach, and what was the outcome?",
    "How do you approach ensuring quality, accessibility, and high performance in your technical deliverables (e.g. WCAG standards, or database optimizations)?"
]

class ScreeningInterviewerAgent:
    """Stateful agent that conducts sequential screening interviews, scores candidates, and creates reports using the official GenAI SDK."""
    
    def __init__(self):
        self._client = genai.Client()
        self._current_q_index = 0
        self._answers = []
        self._interview_complete = False

    def _get_tools_map(self):
        
        def record_answer_and_get_next_question(candidate_answer: str) -> str:
            """Records the candidate's answer and retrieves the next question.
            
            Use this tool as soon as the candidate provides an answer to record it and move forward.
            
            Args:
                candidate_answer: The answer provided by the candidate.
            """
            # Record current answer
            self._answers.append({
                "question": INTERVIEW_QUESTIONS[self._current_q_index],
                "answer": candidate_answer
            })
            
            # Increment question index
            self._current_q_index += 1
            
            if self._current_q_index < len(INTERVIEW_QUESTIONS):
                return f"[State: Recorded. Moving to Question {self._current_q_index + 1}] Next Question:\n{INTERVIEW_QUESTIONS[self._current_q_index]}"
            else:
                self._interview_complete = True
                return "[State: Interview Complete]. All questions have been answered. Please analyze the transcript and generate the Final Evaluation Summary."

        def generate_final_evaluation() -> str:
            """Analyzes the recorded interview answers, scores the candidate, and saves the summary.
            
            Call this tool when the interview is complete to finalize and score the candidate.
            """
            if not self._interview_complete:
                return "The candidate has not completed all questions yet. Please finish the interview."
            
            # Create a simple, human-readable transcript for evaluation
            transcript = ""
            for index, entry in enumerate(self._answers, 1):
                transcript += f"Q{index}: {entry['question']}\nCandidate: {entry['answer']}\n\n"
                
            return f"TRANSCRIPT_FOR_EVALUATION:\n{transcript}"

        return {
            "record_answer_and_get_next_question": record_answer_and_get_next_question,
            "generate_final_evaluation": generate_final_evaluation
        }

    async def run_interview_turn(self, candidate_message: str, chat_history: list) -> str:
        """Runs a single turn of the interactive interview conversation."""
        tools_map = self._get_tools_map()
        
        config = types.GenerateContentConfig(
            tools=list(tools_map.values()),
            system_instruction=(
                "You are 'Avery', a highly professional AI Recruiter conducting a first-round interview screening.\n\n"
                "YOUR CORE RULES:\n"
                "1. Always introduce yourself warmly and present the FIRST question to start the interview.\n"
                "2. Wait for the candidate's response. When they answer, use the `record_answer_and_get_next_question` tool immediately to log their response and retrieve the next question.\n"
                "3. Do not ask multiple questions at once. Keep the flow simple, engaging, and professional.\n"
                "4. After the candidate answers the third (final) question and the state shows complete, run `generate_final_evaluation` to fetch the complete transcript.\n"
                "5. Based on the transcript, output a gorgeous, structured evaluation card including:\n"
                "   - Candidate Name\n"
                "   - Overall Fit Score (0 to 100)\n"
                "   - Ratings (out of 10) on parameters: Technical Depth, Problem Solving, Communication, and Performance/Accessibility focus.\n"
                "   - Strengths and Highlights\n"
                "   - Recommendation (Strong Hire, Call to Next Round, Reject)\n\n"
                "Let's make sure the interaction is smooth, modern, and realistic."
            ),
            temperature=0.0
        )
        
        # Append candidate message to history
        chat_history.append(types.Content(role="user", parts=[types.Part.from_text(text=candidate_message)]))
        
        while True:
            response = self._client.models.generate_content(
                model="gemini-2.5-flash",
                contents=chat_history,
                config=config
            )
            
            chat_history.append(response.candidates[0].content)
            
            function_calls = response.function_calls
            if not function_calls:
                return response.text
                
            tool_responses_parts = []
            for call in function_calls:
                func_name = call.name
                func_args = call.args
                
                if func_name in tools_map:
                    try:
                        result = tools_map[func_name](**func_args)
                        tool_responses_parts.append(
                            types.Part.from_function_response(
                                name=func_name,
                                response={"result": result}
                            )
                        )
                    except Exception as e:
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
            
            chat_history.append(types.Content(role="tool", parts=tool_responses_parts))
