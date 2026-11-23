import os
from google import genai

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

jd_text = """We are looking for a Backend Software Engineer to join our team.
Requirements: Strong experience with Python and building REST APIs.
Familiarity with cloud platforms such as AWS or GCP.
Experience with relational databases like PostgreSQL or MySQL.
Knowledge of Docker and CI/CD pipelines is a plus.
Experience with Kubernetes and distributed systems preferred."""

prompt = f"""Extract the individual skill and experience requirements from the following job description below:

{jd_text}

Output ONLY the requirements,one per line.
Do not include headers, categories, bullet points, numbering, bold text, or any extra commentary.
Each line must be a single short requirement phrase."""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite", 
    contents=prompt
)

requirements = [skill.strip() for skill in response.text.split('\n') if skill.strip()]

for r in requirements:
    print("-", r) 