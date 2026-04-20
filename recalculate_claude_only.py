#!/usr/bin/env python3
"""Recalculate metrics for Claude models only, filtering to common tasks."""

import json

# Load data
with open('results/tasks_20260420_104642.json', 'r') as f:
    tasks = json.load(f)

with open('results/claude-opus-4-6_20260420_104642.jsonl', 'r', encoding='utf-8') as f:
    claude_46_responses = [json.loads(line) for line in f]

with open('results/claude-opus-4-5_20260420_104642.jsonl', 'r', encoding='utf-8') as f:
    claude_45_responses = [json.loads(line) for line in f]

# Map responses
claude_46_map = {r['task_id']: r for r in claude_46_responses}
claude_45_map = {r['task_id']: r for r in claude_45_responses}

# Find tasks where BOTH Claude models answered
common_task_ids = set(claude_46_map.keys()) & set(claude_45_map.keys())
print(f'Total tasks: {len(tasks)}')
print(f'Tasks answered by Claude 4.6: {len(claude_46_map)}')
print(f'Tasks answered by Claude 4.5: {len(claude_45_map)}')
print(f'Common tasks (both answered): {len(common_task_ids)}')
print(f'Filtered out: {len(tasks) - len(common_task_ids)} tasks\n')

# Filter tasks and responses to common only
filtered_tasks = [t for t in tasks if t['id'] in common_task_ids]
filtered_claude_46 = [claude_46_map[tid] for tid in common_task_ids]
filtered_claude_45 = [claude_45_map[tid] for tid in common_task_ids]

# Calculate metrics
def calculate_metrics(responses, tasks):
    task_map = {t['id']: t for t in tasks}
    
    correct = 0
    total = len(responses)
    
    by_difficulty = {}
    by_equivalence = {'equivalent': {'correct': 0, 'total': 0}, 'inequivalent': {'correct': 0, 'total': 0}}
    
    for r in responses:
        task = task_map[r['task_id']]
        pred = r.get('is_equivalent')
        truth = task['equivalent']
        
        if pred == truth:
            correct += 1
        
        # By difficulty
        diff = task['difficulty'].replace('Difficulty.', '')
        if diff not in by_difficulty:
            by_difficulty[diff] = {'correct': 0, 'total': 0}
        by_difficulty[diff]['total'] += 1
        if pred == truth:
            by_difficulty[diff]['correct'] += 1
        
        # By equivalence type
        eq_type = 'equivalent' if truth else 'inequivalent'
        by_equivalence[eq_type]['total'] += 1
        if pred == truth:
            by_equivalence[eq_type]['correct'] += 1
    
    # Convert to percentages
    by_diff_pct = {diff: data['correct']/data['total'] for diff, data in by_difficulty.items()}
    by_eq_pct = {
        'equivalent': by_equivalence['equivalent']['correct'] / by_equivalence['equivalent']['total'],
        'inequivalent': by_equivalence['inequivalent']['correct'] / by_equivalence['inequivalent']['total']
    }
    
    return {
        'accuracy': correct / total,
        'answered': total,
        'total_tasks': len(tasks),
        'by_difficulty': by_diff_pct,
        'by_equivalence': by_eq_pct
    }

claude_46_metrics = calculate_metrics(filtered_claude_46, filtered_tasks)
claude_45_metrics = calculate_metrics(filtered_claude_45, filtered_tasks)

print('=== CLAUDE OPUS 4.6 ===')
print(f"Accuracy: {claude_46_metrics['accuracy']*100:.1f}%")
print(f"Tasks: {claude_46_metrics['answered']}/{claude_46_metrics['total_tasks']}")
print("By Difficulty:")
for diff, acc in sorted(claude_46_metrics['by_difficulty'].items()):
    print(f"  {diff}: {acc*100:.1f}%")
print("By Equivalence:")
print(f"  Equivalent: {claude_46_metrics['by_equivalence']['equivalent']*100:.1f}%")
print(f"  Inequivalent: {claude_46_metrics['by_equivalence']['inequivalent']*100:.1f}%")

print('\n=== CLAUDE OPUS 4.5 ===')
print(f"Accuracy: {claude_45_metrics['accuracy']*100:.1f}%")
print(f"Tasks: {claude_45_metrics['answered']}/{claude_45_metrics['total_tasks']}")
print("By Difficulty:")
for diff, acc in sorted(claude_45_metrics['by_difficulty'].items()):
    print(f"  {diff}: {acc*100:.1f}%")
print("By Equivalence:")
print(f"  Equivalent: {claude_45_metrics['by_equivalence']['equivalent']*100:.1f}%")
print(f"  Inequivalent: {claude_45_metrics['by_equivalence']['inequivalent']*100:.1f}%")

# Save filtered data
filtered_task_ids = list(common_task_ids)
with open('results/filtered_tasks.json', 'w') as f:
    json.dump(filtered_task_ids, f)

print(f'\nFiltered task IDs saved to results/filtered_tasks.json')
