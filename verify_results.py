#!/usr/bin/env python3
"""Verify benchmark results against ground truth."""

import json
import sys

with open('C:/Users/asus/results/gpt-5.4_20260420_101636.jsonl', 'r') as f:
    responses = [json.loads(line) for line in f]

with open('C:/Users/asus/results/tasks_20260420_101636.json', 'r') as f:
    tasks = json.load(f)

task_map = {t['id']: t for t in tasks}

print('=== GPT-5.4 Detailed Analysis ===\n')

correct = 0
wrong = 0

for r in responses:
    task = task_map[r['task_id']]
    pred = r.get('is_equivalent')
    truth = task['equivalent']
    
    status = '✓' if pred == truth else '✗'
    if pred == truth:
        correct += 1
    else:
        wrong += 1
    
    diff = task['difficulty'].replace('Difficulty.', '')
    print(f"Task {r['task_id']:2d} [{diff:7s}] [{status}] pred={pred}, truth={truth} | {task['category']}")

print(f'\nTotal: {correct}/{len(responses)} correct, {wrong} wrong')
print(f'Accuracy: {correct/len(responses)*100:.1f}%')

# By difficulty
print('\n=== By Difficulty ===')
by_diff = {}
for r in responses:
    task = task_map[r['task_id']]
    pred = r.get('is_equivalent')
    truth = task['equivalent']
    diff = task['difficulty'].replace('Difficulty.', '')
    
    if diff not in by_diff:
        by_diff[diff] = {'correct': 0, 'total': 0}
    by_diff[diff]['total'] += 1
    if pred == truth:
        by_diff[diff]['correct'] += 1

for diff, data in sorted(by_diff.items()):
    acc = data['correct'] / data['total'] * 100
    print(f'{diff}: {data["correct"]}/{data["total"]} = {acc:.1f}%')

# By equivalence type
print('\n=== By Equivalence Type ===')
equiv_correct = 0
equiv_total = 0
inequiv_correct = 0
inequiv_total = 0

for r in responses:
    task = task_map[r['task_id']]
    pred = r.get('is_equivalent')
    truth = task['equivalent']
    
    if truth:
        equiv_total += 1
        if pred == truth:
            equiv_correct += 1
    else:
        inequiv_total += 1
        if pred == truth:
            inequiv_correct += 1

print(f"Equivalent pairs: {equiv_correct}/{equiv_total} = {equiv_correct/equiv_total*100:.1f}%")
print(f"Inequivalent pairs: {inequiv_correct}/{inequiv_total} = {inequiv_correct/inequiv_total*100:.1f}%")
