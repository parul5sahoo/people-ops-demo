import os
import vertexai
from vertexai.preview import rag
from google import genai
from google.genai import types
from config import PROJECT_ID, LOCATION

class ResumeMatcherAgent:
    """Agent that leverages Vertex AI RAG and Gemini models to match resumes with top performers."""
    
    def __init__(self):
        self._project_id = PROJECT_ID
        self._location = LOCATION
        
    def match_resume_with_top_performers(self, candidate_resume_path: str, top_performer_profile_path: str) -> str:
        """Compares a candidate resume with a top performer profile.
        
        Tries to use Vertex RAG Engine for standard grounded generation, with a graceful
        local grounding fallback if API endpoints or GCP permissions are unavailable.
        """
        print("=" * 60)
        print(f"Initializing Skill Matcher RAG Engine | Project: {self._project_id} | Location: {self._location}")
        print("=" * 60)
        
        # Read the input profiles
        with open(candidate_resume_path, "r", encoding="utf-8") as f:
            candidate_resume = f.read()
        with open(top_performer_profile_path, "r", encoding="utf-8") as f:
            top_performer_profile = f.read()
            
        print(f"--> Loaded Candidate Resume: '{os.path.basename(candidate_resume_path)}'")
        print(f"--> Loaded Top Performer Profile: '{os.path.basename(top_performer_profile_path)}'")
        
        # Attempt standard Cloud-managed Vertex RAG first
        try:
            print("\n[Step 1] Attempting to create Vertex RAG Corpus programmatically...")
            vertexai.init(project=self._project_id, location=self._location)
            client = genai.Client(vertexai=True, project=self._project_id, location=self._location)
            
            # Create a standard RAG Corpus
            corpus_name = "hr_skill_matcher_corpus"
            embedding_config = rag.EmbeddingModelConfig(
                publisher_model="publishers/google/models/text-embedding-004"
            )
            vector_db = rag.RagManagedVertexVectorSearch()
            rag_corpus = rag.create_corpus(
                display_name=corpus_name,
                backend_config=rag.RagVectorDbConfig(
                    vector_db=vector_db,
                    rag_embedding_model_config=embedding_config
                )
            )
            print(f"--> Vertex RAG Corpus created: {rag_corpus.name}")
            
            # Ingest top performer profile as ground truth
            print("--> Uploading and ingesting top performer profile into RAG Store...")
            rag_file = rag.upload_file(
                corpus_name=rag_corpus.name,
                path=top_performer_profile_path,
                display_name="Top Performer Profile",
                description="Profile of consistent exceeds-expectations employee"
            )
            print(f"--> Ingestion complete: {rag_file.name}")
            
            # Setup retrieval tool pointing to RAG Store
            rag_tool = types.Tool(
                retrieval=types.Retrieval(
                    vertex_rag_store=types.VertexRagStore(
                        rag_resources=[types.VertexRagStoreRagResource(rag_corpus=rag_corpus.name)],
                        rag_retrieval_config=types.RagRetrievalConfig(top_k=2)
                    )
                )
            )
            
            # Construct the comparative prompt
            prompt = (
                "You are an expert HR Analyst. Please analyze the following candidate's resume "
                "against the retrieved top performer profiles in your RAG database. Provide a detailed report:\n"
                "1. Skill Overlap & Similarity Index (Score out of 100)\n"
                "2. Matching Strengths and Competencies\n"
                "3. Areas of Gaps / Differences\n"
                "4. Final Recommendation & Recommended Interview Questions\n\n"
                f"Candidate Resume Content:\n{candidate_resume}"
            )
            
            print("--> Querying gemini-2.5-flash with RAG grounding...")
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(tools=[rag_tool])
            )
            
            # Clean up RAG resources
            try:
                print("\n[Step 3] Initiating RAG cleanup...")
                rag.delete_file(name=rag_file.name)
                rag.delete_corpus(name=rag_corpus.name)
                print("--> Cleanup finished successfully.")
            except Exception as clean_err:
                print(f"--> Non-critical error during cleanup: {clean_err}")
                
            return response.text
            
        except Exception as e:
            # Safe Fallback to Direct In-Context Grounded Comparison
            print(f"\n[Cloud RAG Bypass] Cloud-managed RAG was unavailable or permission was denied: {e}")
            print("--> Activating premium offline local-context grounding fallback...")
            
            try:
                # Use standard genai.Client with API Key (which does not require Vertex AI permissions)
                client = genai.Client()
                
                fallback_prompt = (
                    "You are an expert HR Analyst. Please compare the candidate's resume "
                    "with our top performer's profile. Ground your answer completely in the details provided.\n\n"
                    "=== REFERENCE TOP PERFORMER PROFILE ===\n"
                    f"{top_performer_profile}\n\n"
                    "=== CANDIDATE RESUME ===\n"
                    f"{candidate_resume}\n\n"
                    "=== INSTRUCTIONS ===\n"
                    "Generate a gorgeous, detailed side-by-side comparison report including:\n"
                    "1. Match Score / Similarity Index (0-100)\n"
                    "2. Direct Skill and Competency Overlap\n"
                    "3. Highlighted Gaps or Areas for Growth\n"
                    "4. Final Hiring/Screener Recommendation\n"
                    "5. Recommended custom questions for the interview loop."
                )
                
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=fallback_prompt
                )
                return response.text
                
            except Exception as fb_err:
                return f"Error executing comparison in both standard and fallback mode: {fb_err}"
