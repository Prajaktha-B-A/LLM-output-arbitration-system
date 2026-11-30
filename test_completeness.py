from ollama import Client
from app.critics.completeness import CompletenessCritic


client = Client()

critic = CompletenessCritic(client)

question = "What are the benefits of drinking water?"

response = "Drinking water helps prevent dehydration and supports normal body functions."

result = critic.evaluate(question, response)

print("\n--- COMPLETENESS CRITIC RESULT ---")
print("Dimension:", result.dimension)
print("Score:", result.score)
print("Confidence:", result.overall_confidence)
print("Issues:", result.issues)