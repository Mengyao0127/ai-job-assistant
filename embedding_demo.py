from sentence_transformers import SentenceTransformer, util
model = SentenceTransformer('all-MiniLM-L6-v2')

sentences = [
    "Python backend engineer with REST API experience",
    "Software developer building backend services in Python",
    "Java developer focused on Android apps",
    "Experienced barista who makes great coffee",
]

#Turn each sentence into a vector
embeddings = model.encode(sentences)

#Inspect the first vector:text becomes numbers
print("First sentence vector (first 10 numbers):")
print(embeddings[0][:10])
print("Vector dimension:", len(embeddings[0]))

print("\nSimilarity (closer to 1 = more similar):")
for i in range(1,len(sentences)):
    similarity = util.cos_sim(embeddings[0], embeddings[i])
    print(f"  vs  '{sentences[i]}': {similarity.item():.3f}")