from sentence_transformers import SentenceTransformer, util
model = SentenceTransformer('all-MiniLM-L6-v2')

jd = "Experience working with Android/Java/Objective-C/Python/Golang;Preferred Qualifications:Full-stack development experienceExperience in one or more of the following: private or public cloud, backend architecture, storage system, databases, CI/CD system, build infrastructure and big data."
resume = "Cloud & Infrastructure: AWS (Lambda, S3, DynamoDB, SNS, SQS, EventBridge, CloudWatch, IAM), AWS CDK, Docker,Git, CI/CD"

embeddings = model.encode([jd,resume])
match_score = util.cos_sim(embeddings[0],embeddings[1])
print("Match Score:", f"{match_score.item():.3f}")