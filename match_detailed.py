from sentence_transformers import SentenceTransformer, util
model = SentenceTransformer('all-MiniLM-L6-v2')


jd_requirements = [
       "Experience with cloud infrastructure like AWS",
       "Backend development with REST APIs",
       "Experience with Android mobile development",
       "Familiar with CI/CD pipelines",
   ]
resume_points = [
       "Built serverless pipeline on AWS with Lambda, S3, DynamoDB",
       "Developed REST APIs with FastAPI",
       "Set up CI/CD and Docker in projects",
   ]

jd_embeddings = model.encode(jd_requirements)
resume_embeddings = model.encode(resume_points)

for i ,req in enumerate(jd_requirements):
    scores = util.cos_sim(jd_embeddings[i], resume_embeddings)
    best_score = scores.max().item()
    is_gap = best_score < 0.4
    tag = "GAP" if is_gap else "match"
    print(f"{tag} [{best_score:.3f}] {req}")