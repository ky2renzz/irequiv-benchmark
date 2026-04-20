#!/usr/bin/env python3
"""Analyze equivalent vs inequivalent performance."""

import json

with open('results/tasks_20260420_104642.json', 'r') as f:
    tasks = json.load(f)

with open('results/claude-opus-4-6_20260420_104642.jsonl', 'r') as f:
    responses = [json.loads(line) for line in f]

task_map = {t['id']: t for t in tasks}
resp_map = {r['task_id']: r for r in responses}

equiv_tasks = [t for t in tasks if t['equivalent'] == True]
inequiv_tasks = [t for t in tasks if t['equivalent'] == False]

print('=== EQUIVALENT PAIRS (ground truth=True) ===')
print(f'Total: {len(equiv_tasks)} tasks\n')

equiv_correct = 0
equiv_wrong = 0
for t in equiv_tasks[:10]:  # Show first 10
    r = resp_map[t['id']]
    pred = r.get('is_equivalent')
    correct = pred == t['equivalent']
    if correct:
        equiv_correct += 1
    else:
        equiv_wrong += 1
    status = '+' if correct else '-'
    print(f"Task {t['id']:3d} [{t['difficulty'][:3]}] [{status}] {t['category'][:20]:20s} | pred={pred}, truth={t['equivalent']}")

print(f'\nFirst 10: {equiv_correct}/{equiv_correct+equiv_wrong} correct\n')

print('=== INEQUIVALENT PAIRS (ground truth=False) ===')
print(f'Total: {len(inequiv_tasks)} tasks\n')

inequiv_correct = 0
inequiv_wrong = 0
for t in inequiv_tasks[:10]:  # Show first 10
    r = resp_map[t['id']]
    pred = r.get('is_equivalent')
    correct = pred == t['equivalent']
    if correct:
        inequiv_correct += 1
    else:
        inequiv_wrong += 1
    status = '+' if correct else '-'
    print(f"Task {t['id']:3d} [{t['difficulty'][:3]}] [{status}] {t['category'][:20]:20s} | pred={pred}, truth={t['equivalent']}")

print(f'\nFirst 10: {inequiv_correct}/{inequiv_correct+inequiv_wrong} correct\n')

# Calculate full stats
equiv_correct_total = 0
inequiv_correct_total = 0
for t in tasks:
    r = resp_map[t['id']]
    pred = r.get('is_equivalent')
    if t['equivalent']:
        if pred == True:
            equiv_correct_total += 1
    else:
        if pred == False:
            inequiv_correct_total += 1

print('=== FULL STATISTICS ===')
print(f'Equivalent pairs: {equiv_correct_total}/{len(equiv_tasks)} = {equiv_correct_total/len(equiv_tasks)*100:.1f}%')
print(f'Inequivalent pairs: {inequiv_correct_total}/{len(inequiv_tasks)} = {inequiv_correct_total/len(inequiv_tasks)*100:.1f}%')
