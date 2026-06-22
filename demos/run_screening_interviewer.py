import asyncio
import sys
import os

# Ensure the project root is in the path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import config to initialize the GEMINI_API_KEY environment variable
import config

from src.agents.screening_interviewer import ScreeningInterviewerAgent


async def main():
    print("=" * 60)
    print("DEMO: AI-Led First-Round Screening Interviewer")
    print("=" * 60)
    
    # 1. Initialize the Screening Interviewer Agent
    interviewer = ScreeningInterviewerAgent()
    
    # Initialize a mutable list for chat history
    chat_history = []
    
    # Mock candidate responses for the simulation
    candidate_turns = [
        # Start turn
        "Hello! I am Jane Smith, and I am here for my first-round interview for the Senior Frontend Engineer position.",
        
        # Turn 1 answer
        "I have 5 years of frontend development experience specializing in React and Next.js. "
        "At DevStartup Inc., I led the UI overhaul of our e-commerce platform and built a standard React "
        "design system with TailwindCSS. I am highly comfortable with TypeScript, state management with Redux, and modern build tooling.",
        
        # Turn 2 answer
        "A major challenge was rewriting our checkout pipeline which had significant styling inconsistencies across safari and chrome. "
        "I audited the layout issues, standardized the responsive SCSS classes, set up Storybook documentation for individual components, "
        "and reduced overall bundle size by 20% through lazy-loading, solving the bug for thousands of active daily users.",
        
        # Turn 3 answer
        "I optimize performance by monitoring Core Web Vitals, focusing heavily on LCP and INP using DevTools. "
        "For accessibility, I strictly use semantic HTML, ensure WCAG AA color contrast ratios, configure descriptive ARIA labels, "
        "and audit focus rings to guarantee fully functional keyboard-only navigation."
    ]
    
    print("\nStarting the stateful screening interview...\n")
    
    # Step 0: Introduce and initiate Question 1
    print("Candidate: [Enters the room]")
    print(f"\nCandidate Jane Smith:\n{candidate_turns[0]}")
    response_text = await interviewer.run_interview_turn(candidate_turns[0], chat_history)
    print(f"\nAI Avery:\n{response_text}\n")
    print("-" * 50)
    
    # Step 1: Candidate answers Q1, Agent asks Q2
    print(f"\nCandidate Jane Smith:\n{candidate_turns[1]}")
    response_text = await interviewer.run_interview_turn(candidate_turns[1], chat_history)
    print(f"\nAI Avery:\n{response_text}\n")
    print("-" * 50)
    
    # Step 2: Candidate answers Q2, Agent asks Q3
    print(f"\nCandidate Jane Smith:\n{candidate_turns[2]}")
    response_text = await interviewer.run_interview_turn(candidate_turns[2], chat_history)
    print(f"\nAI Avery:\n{response_text}\n")
    print("-" * 50)
    
    # Step 3: Candidate answers Q3, Agent triggers final scoring evaluation
    print(f"\nCandidate Jane Smith:\n{candidate_turns[3]}")
    response_text = await interviewer.run_interview_turn(candidate_turns[3], chat_history)
    print(f"\nAI Avery:\n{response_text}\n")
    
    print("\n" + "=" * 60)
    print("Screening Interview Complete and Summarized!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())

