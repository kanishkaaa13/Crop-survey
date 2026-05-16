import json

# Load crop rules
with open('data/crop_rules.json', 'r') as f:
    crop_rules = json.load(f)

# Prepare fine-tuning data
fine_tune_data = []

for crop, rules in crop_rules.items():
    prompt = "Provide agricultural advisory for " + crop + " crop in Maharashtra, India."
    completion = "Water: " + rules['water'] + "\nFertilizer: " + rules['fertilizer'] + "\nPest Management: " + rules['pest'] + "\nHarvest Time: " + str(rules['harvest_days']) + " days"

    entry = {
        "messages": [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": completion}
        ]
    }
    fine_tune_data.append(entry)

# Add some general examples
general_examples = [
    {
        "messages": [
            {"role": "user", "content": "What should I do if my crop has yellow leaves?"},
            {"role": "assistant", "content": "Yellow leaves may indicate nutrient deficiency or pest attack. Check for nitrogen deficiency and apply urea. Also inspect for aphids or other pests."}
        ]
    },
    {
        "messages": [
            {"role": "user", "content": "How to improve soil fertility for Maharashtra crops?"},
            {"role": "assistant", "content": "Use organic manure, crop rotation, and balanced fertilizers. For Maharashtra's black soil, maintain pH between 6.5-7.5."}
        ]
    }
]

fine_tune_data.extend(general_examples)

# Save to JSONL
with open('data/llm_fine_tune_data.jsonl', 'w') as f:
    for entry in fine_tune_data:
        f.write(json.dumps(entry) + '\n')

print("Created " + str(len(fine_tune_data)) + " fine-tuning examples in data/llm_fine_tune_data.jsonl")