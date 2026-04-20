"""Generate visualizations for Claude models only - Terminal style."""

import json
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from typing import Dict, List
import os

# Terminal style configuration
plt.style.use('dark_background')
plt.rcParams['font.family'] = 'monospace'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.facecolor'] = '#000000'
plt.rcParams['figure.facecolor'] = '#000000'
plt.rcParams['axes.edgecolor'] = '#ffffff'
plt.rcParams['axes.labelcolor'] = '#ffffff'
plt.rcParams['xtick.color'] = '#ffffff'
plt.rcParams['ytick.color'] = '#ffffff'
plt.rcParams['text.color'] = '#ffffff'
plt.rcParams['grid.color'] = '#333333'
plt.rcParams['grid.linestyle'] = '-'

def _get_display_name(m, max_len=20):
    """Convert model name to display name."""
    base = m.split('_')[0]  # Remove date suffix
    if '4-' in base:
        return f"pplx claude opus {'.'.join(base.split('-')[-2:])}"
    return f"pplx {m.replace('_', '/').split('/')[-1][:max_len]}"

def load_results(results_dir):
    """Load results from directory."""
    responses = {}
    
    jsonl_files = [f for f in os.listdir(results_dir) if f.endswith('.jsonl') and 'claude' in f]
    for f in jsonl_files:
        model_name = f.replace('.jsonl', '')
        with open(os.path.join(results_dir, f), 'r', encoding='utf-8') as file:
            responses[model_name] = [json.loads(line) for line in file]
    
    with open(os.path.join(results_dir, 'tasks_20260420_104642.json'), 'r') as f:
        tasks = json.load(f)
    
    with open(os.path.join(results_dir, 'metrics_20260420_104642.json'), 'r') as f:
        metrics = json.load(f)
    
    return responses, tasks, metrics


def plot_accuracy_comparison(metrics: Dict, output_path: str):
    """Plot overall accuracy comparison for Claude models only."""
    claude_metrics = {k: v for k, v in metrics.items() if 'claude' in k}
    models = list(claude_metrics.keys())
    accuracies = [claude_metrics[m]['accuracy'] * 100 for m in models]
    
    display_names = [_get_display_name(m) for m in models]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#ffffff', '#cccccc']
    bars = ax.bar(display_names, accuracies, color=colors[:len(models)], edgecolor='white', linewidth=2)
    
    for bar, acc in zip(bars, accuracies):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{acc:.1f}%',
                ha='center', va='bottom', fontsize=12, fontweight='bold', color='white')
    
    ax.set_ylabel('Accuracy (%)', fontsize=12, color='white')
    ax.set_title('IREquiv Benchmark: Claude Models Accuracy', fontsize=14, fontweight='bold', color='white')
    ax.set_ylim(0, 100)
    ax.axhline(y=50, color='red', linestyle='--', alpha=0.7, linewidth=2, label='Random baseline')
    ax.legend()
    ax.grid(True, alpha=0.3, color='#444444')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#000000')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_accuracy_by_difficulty(metrics: Dict, output_path: str):
    """Plot accuracy by difficulty for Claude models only."""
    claude_metrics = {k: v for k, v in metrics.items() if 'claude' in k}
    models = list(claude_metrics.keys())
    difficulties = ['EASY', 'MEDIUM', 'HARD', 'EXPERT']
    
    data = {model: [] for model in models}
    for model in models:
        by_diff = claude_metrics[model].get('by_difficulty', {})
        for diff in difficulties:
            data[model].append(by_diff.get(diff, 0) * 100)
    
    x = np.arange(len(difficulties))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    colors = ['#ffffff', '#cccccc']
    for i, model in enumerate(models):
        display_name = _get_display_name(model, 15)
        offset = width * (i - len(models)/2 + 0.5)
        bars = ax.bar(x + offset, data[model], width, label=display_name,
                       color=colors[i], edgecolor='white', linewidth=2)
        
        for bar, val in zip(bars, data[model]):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{val:.0f}',
                    ha='center', va='bottom', fontsize=9, color='white')
    
    ax.set_ylabel('Accuracy (%)', fontsize=12, color='white')
    ax.set_title('IREquiv Benchmark: Claude Models by Difficulty', fontsize=14, fontweight='bold', color='white')
    ax.set_xticks(x)
    ax.set_xticklabels(difficulties)
    ax.set_ylim(0, 105)
    ax.axhline(y=50, color='red', linestyle='--', alpha=0.5, linewidth=2)
    ax.legend()
    ax.grid(True, alpha=0.3, color='#444444')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#000000')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_equivalence_breakdown(metrics: Dict, output_path: str):
    """Plot equivalence breakdown for Claude models only."""
    claude_metrics = {k: v for k, v in metrics.items() if 'claude' in k}
    models = list(claude_metrics.keys())
    
    equiv_data = []
    inequiv_data = []
    
    for model in models:
        by_eq = claude_metrics[model].get('by_equivalence', {})
        equiv_data.append(by_eq.get('equivalent', 0) * 100)
        inequiv_data.append(by_eq.get('inequivalent', 0) * 100)
    
    display_names = [_get_display_name(m) for m in models]
    
    x = np.arange(len(models))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars1 = ax.bar(x - width/2, equiv_data, width, label='Equivalent Pairs',
                   color='#ffffff', edgecolor='white', linewidth=2)
    bars2 = ax.bar(x + width/2, inequiv_data, width, label='Inequivalent Pairs',
                   color='#cccccc', edgecolor='white', linewidth=2)
    
    for bars in [bars1, bars2]:
        for bar, val in zip(bars, equiv_data + inequiv_data):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{val:.0f}',
                    ha='center', va='bottom', fontsize=9, color='white')
    
    ax.set_ylabel('Accuracy (%)', fontsize=12, color='white')
    ax.set_title('IREquiv Benchmark: Claude Models by Equivalence Type', fontsize=14, fontweight='bold', color='white')
    ax.set_xticks(x)
    ax.set_xticklabels(display_names)
    ax.set_ylim(0, 105)
    ax.legend()
    ax.grid(True, alpha=0.3, color='#444444')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#000000')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_token_usage(responses: Dict, output_path: str):
    """Plot token usage comparison."""
    models = list(responses.keys())
    
    prompt_tokens = []
    completion_tokens = []
    total_tokens = []
    
    for model in models:
        p_tokens = [r.get('tokens_prompt', 0) for r in responses[model]]
        c_tokens = [r.get('tokens_completion', 0) for r in responses[model]]
        
        prompt_tokens.append(sum(p_tokens) / len(p_tokens))
        completion_tokens.append(sum(c_tokens) / len(c_tokens))
        total_tokens.append((sum(p_tokens) + sum(c_tokens)) / len(p_tokens))
    
    display_names = [_get_display_name(m) for m in models]
    
    x = np.arange(len(models))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#ffffff', '#cccccc', '#888888']
    bars1 = ax.bar(x - width, prompt_tokens, width, label='Prompt Tokens',
                   color=colors[0], edgecolor='white', linewidth=2)
    bars2 = ax.bar(x, completion_tokens, width, label='Completion Tokens',
                   color=colors[1], edgecolor='white', linewidth=2)
    bars3 = ax.bar(x + width, total_tokens, width, label='Total Tokens',
                   color=colors[2], edgecolor='white', linewidth=2)
    
    for bars in [bars1, bars2, bars3]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 5,
                    f'{height:.0f}',
                    ha='center', va='bottom', fontsize=9, color='white')
    
    ax.set_ylabel('Average Tokens', fontsize=12, color='white')
    ax.set_title('IREquiv Benchmark: Token Usage by Model', fontsize=14, fontweight='bold', color='white')
    ax.set_xticks(x)
    ax.set_xticklabels(display_names)
    ax.legend()
    ax.grid(True, alpha=0.3, color='#444444')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#000000')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_latency_by_task(responses: Dict, tasks: List, output_path: str):
    """Plot latency distribution by task difficulty."""
    task_map = {t['id']: t for t in tasks}
    
    models = list(responses.keys())
    difficulties = ['EASY', 'MEDIUM', 'HARD', 'EXPERT']
    
    data = {model: {diff: [] for diff in difficulties} for model in models}
    
    for model in models:
        for r in responses[model]:
            task = task_map[r['task_id']]
            diff = task['difficulty'].replace('Difficulty.', '')
            if diff in data[model]:
                data[model][diff].append(r.get('latency_ms', 0) / 1000)  # Convert to seconds
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()
    
    colors = ['#ffffff', '#cccccc']
    for idx, diff in enumerate(difficulties):
        ax = axes[idx]
        
        for i, model in enumerate(models):
            latencies = data[model][diff]
            if latencies:
                display_name = _get_display_name(model, 15)
                ax.hist(latencies, bins=15, alpha=0.7, label=display_name, color=colors[i], edgecolor='white', linewidth=1)
        
        ax.set_xlabel('Latency (seconds)', fontsize=10, color='white')
        ax.set_ylabel('Count', fontsize=10, color='white')
        ax.set_title(f'{diff} Tasks', fontsize=12, fontweight='bold', color='white')
        ax.legend()
        ax.grid(True, alpha=0.3, color='#444444')
    
    plt.suptitle('IREquiv Benchmark: Latency Distribution by Difficulty', fontsize=14, fontweight='bold', color='white')
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#000000')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_confidence_vs_accuracy(responses: Dict, tasks: List, output_path: str):
    """Plot confidence vs accuracy relationship."""
    task_map = {t['id']: t for t in tasks}
    
    models = list(responses.keys())
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    
    colors = ['#ffffff', '#cccccc']
    for idx, model in enumerate(models):
        ax = axes[idx]
        
        confidences = []
        accuracies = []
        
        for r in responses[model]:
            task = task_map[r['task_id']]
            conf = r.get('confidence')
            if conf is not None:
                confidences.append(conf)
                is_correct = r.get('is_equivalent') == task['equivalent']
                accuracies.append(1 if is_correct else 0)
        
        # Bin by confidence
        bins = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
        bin_accuracies = []
        bin_centers = []
        
        for i in range(len(bins) - 1):
            mask = [(c >= bins[i]) and (c < bins[i+1]) for c in confidences]
            if sum(mask) > 0:
                bin_acc = sum([a for a, m in zip(accuracies, mask) if m]) / sum(mask)
                bin_accuracies.append(bin_acc)
                bin_centers.append((bins[i] + bins[i+1]) / 2)
        
        display_name = _get_display_name(model, 15)
        ax.plot(bin_centers, bin_accuracies, 'o-', linewidth=2, markersize=8, label=display_name, color=colors[idx], markeredgecolor='white')
        ax.plot([0, 1], [0, 1], 'r--', alpha=0.7, linewidth=2, label='Perfect Calibration')
        
        ax.set_xlabel('Confidence', fontsize=12, color='white')
        ax.set_ylabel('Accuracy', fontsize=12, color='white')
        ax.set_title(f'{display_name}', fontsize=12, fontweight='bold', color='white')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.grid(True, alpha=0.3, color='#444444')
        ax.legend()
    
    plt.suptitle('IREquiv Benchmark: Confidence Calibration', fontsize=14, fontweight='bold', color='white')
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#000000')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_error_by_category(responses: Dict, tasks: List, output_path: str):
    """Plot error rate by task category."""
    task_map = {t['id']: t for t in tasks}
    
    # Build response maps
    resp_maps = {}
    for model in responses:
        resp_maps[model] = {r['task_id']: r for r in responses[model]}
    
    models = list(responses.keys())
    
    # Get all categories
    categories = set()
    for t in tasks:
        categories.add(t['category'])
    categories = sorted(list(categories))
    
    error_rates = {model: [] for model in models}
    
    for model in models:
        for cat in categories:
            cat_tasks = [t for t in tasks if t['category'] == cat]
            errors = 0
            total = 0
            
            for t in cat_tasks:
                r = resp_maps[model].get(t['id'])
                if r:
                    total += 1
                    if r.get('is_equivalent') != t['equivalent']:
                        errors += 1
            
            if total > 0:
                error_rates[model].append(errors / total * 100)
            else:
                error_rates[model].append(0)
    
    display_names = [_get_display_name(m) for m in models]
    
    x = np.arange(len(categories))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    colors = ['#ffffff', '#cccccc']
    for i, model in enumerate(models):
        offset = width * (i - len(models)/2 + 0.5)
        bars = ax.bar(x + offset, error_rates[model], width, label=display_names[i],
                       color=colors[i], edgecolor='white', linewidth=2)
        
        for bar, val in zip(bars, error_rates[model]):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{val:.0f}%',
                    ha='center', va='bottom', fontsize=8, color='white')
    
    ax.set_ylabel('Error Rate (%)', fontsize=12, color='white')
    ax.set_title('IREquiv Benchmark: Error Rate by Task Category', fontsize=14, fontweight='bold', color='white')
    ax.set_xticks(x)
    ax.set_xticklabels(categories, rotation=45, ha='right')
    ax.legend()
    ax.set_ylim(0, 105)
    ax.grid(True, alpha=0.3, color='#444444')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#000000')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_token_efficiency(responses: Dict, tasks: List, output_path: str):
    """Plot accuracy per 1000 tokens (efficiency)."""
    task_map = {t['id']: t for t in tasks}
    
    models = list(responses.keys())
    
    efficiencies = []
    display_names = []
    
    for model in models:
        total_tokens = 0
        correct = 0
        
        for r in responses[model]:
            task = task_map[r['task_id']]
            total_tokens += r.get('tokens_prompt', 0) + r.get('tokens_completion', 0)
            if r.get('is_equivalent') == task['equivalent']:
                correct += 1
        
        accuracy = correct / len(responses[model])
        avg_tokens = total_tokens / len(responses[model])
        efficiency = accuracy / (avg_tokens / 1000)  # Accuracy per 1000 tokens
        
        efficiencies.append(efficiency)
        display_names.append(_get_display_name(model))
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#ffffff', '#cccccc']
    bars = ax.bar(display_names, efficiencies, color=colors[:len(models)], edgecolor='white', linewidth=2)
    
    for bar, eff in zip(bars, efficiencies):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{eff:.3f}',
                ha='center', va='bottom', fontsize=12, fontweight='bold', color='white')
    
    ax.set_ylabel('Accuracy per 1000 Tokens', fontsize=12, color='white')
    ax.set_title('IREquiv Benchmark: Token Efficiency', fontsize=14, fontweight='bold', color='white')
    ax.grid(True, alpha=0.3, color='#444444')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='#000000')
    plt.close()
    
    print(f"Saved: {output_path}")


def create_all_visualizations(results_dir, plots_dir):
    """Create all visualizations for Claude models only."""
    os.makedirs(plots_dir, exist_ok=True)
    
    responses, tasks, metrics = load_results(results_dir)
    
    print("Generating Claude-only visualizations...")
    
    plot_accuracy_comparison(metrics, os.path.join(plots_dir, 'claude_accuracy_overall.png'))
    plot_accuracy_by_difficulty(metrics, os.path.join(plots_dir, 'claude_accuracy_by_difficulty.png'))
    plot_equivalence_breakdown(metrics, os.path.join(plots_dir, 'claude_equivalence_breakdown.png'))
    plot_token_usage(responses, os.path.join(plots_dir, 'claude_token_usage.png'))
    plot_latency_by_task(responses, tasks, os.path.join(plots_dir, 'claude_latency_by_task.png'))
    plot_confidence_vs_accuracy(responses, tasks, os.path.join(plots_dir, 'claude_confidence_calibration.png'))
    plot_error_by_category(responses, tasks, os.path.join(plots_dir, 'claude_error_by_category.png'))
    plot_token_efficiency(responses, tasks, os.path.join(plots_dir, 'claude_token_efficiency.png'))
    
    print("\nAll Claude-only visualizations generated!")


if __name__ == '__main__':
    create_all_visualizations('results', 'plots')
