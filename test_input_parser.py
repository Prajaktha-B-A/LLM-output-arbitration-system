from app.graph.nodes import parse_input


state = {
    "question": "What are the benefits of exercise?",
    "response": "Exercise improves cardiovascular health and supports overall fitness.",
}

result = parse_input(state)

print("\n--- INPUT PARSER TEST ---")
print("Question:", result["question"])
print("Response:", result["response"])
print("Input parsing: OK")