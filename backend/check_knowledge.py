import json
import os

# Count entries in each knowledge file
knowledge_dir = 'knowledge'
files = ['backend_dev.json', 'frontend_dev.json', 'algorithms_ds.json', 
         'data_structures_real.json', 'job_requirements.json']

print("=" * 60)
print("RAG KNOWLEDGE BASE ANALYSIS")
print("=" * 60)

total_entries = 0
for filename in files:
    filepath = os.path.join(knowledge_dir, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            count = len(data) if isinstance(data, list) else len(data.keys())
            total_entries += count
            print(f"{filename:30} {count:3} entries")
    else:
        print(f"{filename:30} NOT FOUND")

print("=" * 60)
print(f"{'TOTAL':30} {total_entries:3} entries")
print("=" * 60)

# Check structure of one entry
print("\nSample Entry Structure (backend_dev.json):")
with open(os.path.join(knowledge_dir, 'backend_dev.json'), 'r', encoding='utf-8') as f:
    data = json.load(f)
    if data:
        sample = data[0]
        print(json.dumps(sample, indent=2)[:500] + "...")
