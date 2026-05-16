import json

with open('data/crop_rules.json', 'r') as f:
    crop_rules = json.load(f)

fine_tune_data = []

for crop, rules in crop_rules.items():
    prompt = "Provide agricultural advisory for " + crop + " crop in Maharashtra, India."
    completion = "Water: " + rules['water'] + "\nFertilizer: " + rules['fertilizer'] + "\nPest: " + rules['pest'] + "\nHarvest: " + str(rules['harvest_days']) + " days"
    entry = {
        "messages": [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": completion}
        ]
    }
    fine_tune_data.append(entry)

with open('data/llm_fine_tune_data.jsonl', 'w') as f:
    for entry in fine_tune_data:
        f.write(json.dumps(entry) + '\n')

print("Done")