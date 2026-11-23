import os
from google import genai
from sentence_transformers import SentenceTransformer, util 

#----Setup
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
model = SentenceTransformer('all-MiniLM-L6-v2')  # Load the pre-trained model

jd_text = """We are looking for a Backend Software Engineer to join our team.
Requirements: Strong experience with Python and building REST APIs. 
Familiarity with cloud platforms such as AWS or GCP.
Experience with relational databases like PostgreSQL or MySQL.
Knowledge of Docker and CI/CD pipelines is a plus.
Experience with Kubernetes and distributed systems preferred."""

resume_points = [
   "Built serverless pipeline on AWS with Lambda, S3, DynamoDB",
    "Developed REST APIs with FastAPI",
    "Set up CI/CD and Docker in projects",
    "Built an LSM-Tree key-value storage engine in Java",
]

#---Part1:Extract requirements from JD using LLM
prompt = f"""Extract the individual skill and experience requirements from the following job description below:
{jd_text}
Output ONLY the requirements, one per line.
Do not include headers, categories, bullet points, numbering, bold text, or any extra commentary.
Each line must be a single short requirement phrase."""     

response = client.models.generate_content(
    model="gemini-3.5-flash-lite", contents=[prompt])
jd_requirements = [line.strip("- ").strip() for line in response.text.split("\n") if line.strip()]

#---Part2:Match resume points with JD requirements using embeddings
jd_embeddings = model.encode(jd_requirements)
resume_embeddings = model.encode(resume_points)

print("Matching Resume Points with Job Description Requirements:\n")
for i, req in enumerate(jd_requirements):
    scores = util.cos_sim(jd_embeddings[i],resume_embeddings)
    best = scores.max().item()
    tag = "GAP" if best < 0.4 else "MATCH"
    print(f"[{tag}] {best:.3f} {req}")
