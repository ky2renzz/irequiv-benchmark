#!/usr/bin/env python3
"""Verify ground truth is correct."""

import json

with open('C:/Users/asus/results/tasks_20260420_101636.json', 'r') as f:
    tasks = json.load(f)

with open('C:/Users/asus/results/gpt-5.4_20260420_101636.jsonl', 'r') as f:
    responses = [json.loads(line) for line in f]

task_map = {t['id']: t for t in tasks}
resp_map = {r['task_id']: r for r in responses}

print('=== EXPERT Tasks (ground truth verification) ===\n')
expert_tasks = [t for t in tasks if t['difficulty'] == 'Difficulty.EXPERT']
for t in expert_tasks:
    r = resp_map[t['id']]
    print(f"Task {t['id']}: {t['category']}")
    print(f"  Ground truth: equivalent={t['equivalent']}")
    print(f"  GPT-5.4: is_equivalent={r.get('is_equivalent')}")
    print(f"  Match: {r.get('is_equivalent') == t['equivalent']}")
    print()

print('\n=== HARD Tasks (ground truth verification) ===\n')
hard_tasks = [t for t in tasks if t['difficulty'] == 'Difficulty.HARD']
for t in hard_tasks:
    r = resp_map[t['id']]
    print(f"Task {t['id']}: {t['category']}")
    print(f"  Ground truth: equivalent={t['equivalent']}")
    print(f"  GPT-5.4: is_equivalent={r.get('is_equivalent')}")
    print(f"  Match: {r.get('is_equivalent') == t['equivalent']}")
    print()
