"""
Visualization and statistical analysis for IREquiv benchmark results.
"""

import json
import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List
from scipy import stats

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

def load_results(results_dir: str) -> tuple:
    """Load all results from directory."""
    responses = {}
    tasks = None
    metrics = None
    
    # Find the latest files
    jsonl_files = [f for f in os.listdir(results_dir) if f.endswith('.jsonl')]
    tasks_files = [f for f in os.listdir(results_dir) if f.startswith('tasks_') and f.endswith('.json')]
    metrics_files = [f for f in os.listdir(results_dir) if f.startswith('metrics_') and f.endswith('.json')]
    
    for f in jsonl_files:
        model = f.replace('.jsonl', '').rsplit('_', 1)[0]
        filepath = os.path.join(results_dir, f)
        
        model_responses = []
        with open(filepath, 'r', encoding='utf-8') as file:
            for line in file:
                model_responses.append(json.loads(line))
        responses[model] = model_responses
    
    if tasks_files:
        with open(os.path.join(results_dir, tasks_files[-1]), 'r') as f:
            tasks = json.load(f)
    
    if metrics_files:
        with open(os.path.join(results_dir, metrics_files[-1]), 'r') as f:
            metrics = json.load(f)
    
    return responses, tasks, metrics


def plot_accuracy_comparison(metrics: Dict, output_path: str):
    """Plot overall accuracy comparison."""
    models = list(metrics.keys())
    accuracies = [metrics[m]['accuracy'] * 100 for m in models]
    
    display_names = [m.replace('_', '/').split('/')[-1][:20] for m in models]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    bars = ax.bar(display_names, accuracies, color=colors[:len(models)], edgecolor='black', linewidth=1.5)
    
    for bar, acc in zip(bars, accuracies):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{acc:.1f}%',
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    ax.set_ylabel('Accuracy (%)', fontsize=12)
    ax.set_title('IREquiv Benchmark: Overall Accuracy by Model', fontsize=14, fontweight='bold')
    ax.set_ylim(0, 100)
    ax.axhline(y=50, color='red', linestyle='--', alpha=0.5, label='Random baseline')
    ax.legend()
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_accuracy_by_difficulty(metrics: Dict, output_path: str):
    """Plot accuracy broken down by difficulty."""
    models = list(metrics.keys())
    difficulties = ['EASY', 'MEDIUM', 'HARD', 'EXPERT']
    
    data = {model: [] for model in models}
    for model in models:
        by_diff = metrics[model].get('by_difficulty', {})
        for diff in difficulties:
            data[model].append(by_diff.get(diff, 0) * 100)
    
    x = np.arange(len(difficulties))
    width = 0.25
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    for i, model in enumerate(models):
        display_name = model.replace('_', '/').split('/')[-1][:15]
        offset = width * (i - len(models)/2 + 0.5)
        bars = ax.bar(x + offset, data[model], width, label=display_name,
                       color=colors[i], edgecolor='black', linewidth=1)
        
        for bar, val in zip(bars, data[model]):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{val:.0f}',
                    ha='center', va='bottom', fontsize=9)
    
    ax.set_ylabel('Accuracy (%)', fontsize=12)
    ax.set_title('IREquiv Benchmark: Accuracy by Difficulty Level', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(difficulties)
    ax.set_ylim(0, 105)
    ax.axhline(y=50, color='red', linestyle='--', alpha=0.3)
    ax.legend()
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_equivalence_breakdown(metrics: Dict, output_path: str):
    """Plot accuracy on equivalent vs inequivalent pairs."""
    models = list(metrics.keys())
    
    equiv_data = []
    inequiv_data = []
    
    for model in models:
        by_eq = metrics[model].get('by_equivalence', {})
        equiv_data.append(by_eq.get('equivalent', 0) * 100)
        inequiv_data.append(by_eq.get('inequivalent', 0) * 100)
    
    display_names = [m.replace('_', '/').split('/')[-1][:15] for m in models]
    
    x = np.arange(len(models))
    width = 0.35
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    bars1 = ax.bar(x - width/2, equiv_data, width, label='Equivalent pairs', 
                   color='#2ca02c', edgecolor='black', linewidth=1)
    bars2 = ax.bar(x + width/2, inequiv_data, width, label='Inequivalent pairs',
                   color='#d62728', edgecolor='black', linewidth=1)
    
    # Add value labels
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{height:.0f}%',
                    ha='center', va='bottom', fontsize=10)
    
    ax.set_ylabel('Accuracy (%)', fontsize=12)
    ax.set_title('IREquiv Benchmark: Accuracy by Pair Type', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(display_names)
    ax.set_ylim(0, 105)
    ax.legend()
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_latency_comparison(responses: Dict, output_path: str):
    """Plot latency distribution."""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    
    for i, (model, resps) in enumerate(responses.items()):
        latencies = [r['latency_ms'] for r in resps if r.get('latency_ms')]
        if latencies:
            display_name = model.replace('_', '/').split('/')[-1][:15]
            ax.hist(latencies, bins=20, alpha=0.6, label=display_name, 
                   color=colors[i], edgecolor='black')
    
    ax.set_xlabel('Latency (ms)', fontsize=12)
    ax.set_ylabel('Frequency', fontsize=12)
    ax.set_title('IREquiv Benchmark: Response Latency Distribution', fontsize=14, fontweight='bold')
    ax.legend()
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved: {output_path}")


def plot_confidence_calibration(responses: Dict, tasks: List, output_path: str):
    """Plot confidence vs accuracy calibration."""
    # Create task lookup
    task_map = {t['id']: t for t in tasks}
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
    
    for i, (model, resps) in enumerate(responses.items()):
        # Bin by confidence
        conf_bins = np.arange(0, 1.1, 0.1)
        bin_accuracies = []
        bin_centers = []
        
        for j in range(len(conf_bins) - 1):
            low, high = conf_bins[j], conf_bins[j+1]
            bin_resps = [r for r in resps 
                        if r.get('confidence') is not None 
                        and low <= r['confidence'] < high]
            
            if bin_resps:
                correct = 0
                for r in bin_resps:
                    task = task_map.get(r['task_id'])
                    if task and r.get('is_equivalent') == task.get('equivalent'):
                        correct += 1
                
                bin_accuracies.append(correct / len(bin_resps) * 100)
                bin_centers.append((low + high) / 2 * 100)
        
        if bin_centers:
            display_name = model.replace('_', '/').split('/')[-1][:15]
            ax.plot(bin_centers, bin_accuracies, 'o-', label=display_name,
                   color=colors[i], linewidth=2, markersize=8)
    
    # Perfect calibration line
    ax.plot([0, 100], [0, 100], 'k--', alpha=0.5, label='Perfect calibration')
    
    ax.set_xlabel('Confidence (%)', fontsize=12)
    ax.set_ylabel('Actual Accuracy (%)', fontsize=12)
    ax.set_title('IREquiv Benchmark: Confidence Calibration', fontsize=14, fontweight='bold')
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved: {output_path}")


def generate_heatmap(responses: Dict, tasks: List, output_path: str):
    """Generate heatmap of correct/incorrect by task."""
    task_map = {t['id']: t for t in tasks}
    
    # Sort tasks by difficulty
    sorted_tasks = sorted(tasks, key=lambda t: t.get('difficulty', ''))
    task_ids = [t['id'] for t in sorted_tasks]
    
    models = list(responses.keys())
    
    # Create correctness matrix
    matrix = np.zeros((len(models), len(task_ids)))
    
    for i, model in enumerate(models):
        for j, task_id in enumerate(task_ids):
            task = task_map.get(task_id)
            resp = next((r for r in responses[model] if r['task_id'] == task_id), None)
            
            if resp and task:
                if resp.get('is_equivalent') == task.get('equivalent'):
                    matrix[i, j] = 1
                else:
                    matrix[i, j] = 0
            else:
                matrix[i, j] = -1  # Missing
    
    fig, ax = plt.subplots(figsize=(16, 6))
    
    # Custom colormap: red (wrong), green (correct), gray (missing)
    cmap = plt.cm.RdYlGn
    
    im = ax.imshow(matrix, cmap=cmap, aspect='auto', vmin=-0.5, vmax=1)
    
    ax.set_yticks(range(len(models)))
    ax.set_yticklabels([m.replace('_', '/').split('/')[-1][:20] for m in models])
    ax.set_xlabel('Task ID', fontsize=12)
    ax.set_title('IREquiv Benchmark: Task-by-Task Performance Heatmap', fontsize=14, fontweight='bold')
    
    # Add vertical lines between difficulties
    diff_boundaries = []
    current_diff = None
    for j, task_id in enumerate(task_ids):
        task = task_map.get(task_id)
        if task:
            diff = task.get('difficulty')
            if diff != current_diff:
                if j > 0:
                    diff_boundaries.append(j - 0.5)
                current_diff = diff
    
    for boundary in diff_boundaries:
        ax.axvline(x=boundary, color='white', linewidth=2)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Saved: {output_path}")


def statistical_significance_test(responses: Dict, tasks: List) -> Dict:
    """Perform statistical significance tests."""
    models = list(responses.keys())
    
    if len(models) < 2:
        return {}
    
    task_map = {t['id']: t for t in tasks}
    
    # Get correctness arrays
    correctness = {}
    for model in models:
        correctness[model] = []
        for resp in responses[model]:
            task = task_map.get(resp['task_id'])
            if task:
                is_correct = resp.get('is_equivalent') == task.get('equivalent')
                correctness[model].append(1 if is_correct else 0)
    
    # McNemar's test for each pair
    results = {}
    for i, m1 in enumerate(models):
        for m2 in models[i+1:]:
            # Build contingency table
            both_right = sum(a and b for a, b in zip(correctness[m1], correctness[m2]))
            m1_right_m2_wrong = sum(a and not b for a, b in zip(correctness[m1], correctness[m2]))
            m1_wrong_m2_right = sum(not a and b for a, b in zip(correctness[m1], correctness[m2]))
            both_wrong = sum(not a and not b for a, b in zip(correctness[m1], correctness[m2]))
            
            # McNemar test
            if m1_right_m2_wrong + m1_wrong_m2_right > 0:
                statistic = (abs(m1_right_m2_wrong - m1_wrong_m2_right) - 1) ** 2 / (m1_right_m2_wrong + m1_wrong_m2_right)
                p_value = 1 - stats.chi2.cdf(statistic, 1)
            else:
                statistic = 0
                p_value = 1.0
            
            results[f"{m1} vs {m2}"] = {
                'mcnemar_statistic': statistic,
                'p_value': p_value,
                'significant': p_value < 0.05,
                'm1_better': m1_right_m2_wrong > m1_wrong_m2_right,
                'both_right': both_right,
                'm1_right_m2_wrong': m1_right_m2_wrong,
                'm1_wrong_m2_right': m1_wrong_m2_right,
                'both_wrong': both_wrong
            }
    
    return results


def generate_report(responses: Dict, tasks: List, metrics: Dict, output_path: str):
    """Generate comprehensive text report."""
    
    stats_results = statistical_significance_test(responses, tasks)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("="*80 + "\n")
        f.write("IREquiv Benchmark Report\n")
        f.write("Interaction Net Equivalence Testing for LLMs\n")
        f.write("="*80 + "\n\n")
        
        f.write("EXECUTIVE SUMMARY\n")
        f.write("-"*40 + "\n")
        f.write(f"Total Tasks: {len(tasks)}\n")
        f.write(f"Models Evaluated: {len(metrics)}\n\n")
        
        f.write("MODEL RANKINGS (by overall accuracy)\n")
        f.write("-"*40 + "\n")
        sorted_models = sorted(metrics.items(), key=lambda x: x[1]['accuracy'], reverse=True)
        for i, (model, m) in enumerate(sorted_models, 1):
            acc = m['accuracy'] * 100
            answered = m['answered']
            total = m['total_tasks']
            f.write(f"{i}. {model}: {acc:.1f}% ({answered}/{total} answered)\n")
        f.write("\n")
        
        f.write("DETAILED METRICS\n")
        f.write("-"*40 + "\n\n")
        
        for model, m in metrics.items():
            f.write(f"\n{model}\n")
            f.write("~"*len(model) + "\n")
            f.write(f"  Overall Accuracy: {m['accuracy']*100:.1f}%\n")
            f.write(f"  Tasks Answered: {m['answered']}/{m['total_tasks']}\n")
            f.write(f"  Errors: {m['errors']}\n\n")
            
            f.write("  By Difficulty:\n")
            for diff, acc in m['by_difficulty'].items():
                f.write(f"    {diff}: {acc*100:.1f}%\n")
            
            f.write("\n  By Equivalence Type:\n")
            by_eq = m.get('by_equivalence', {})
            f.write(f"    Equivalent pairs: {by_eq.get('equivalent', 0)*100:.1f}%\n")
            f.write(f"    Inequivalent pairs: {by_eq.get('inequivalent', 0)*100:.1f}%\n")
            
            if m.get('latency_ms'):
                f.write("\n  Latency:\n")
                f.write(f"    Mean: {m['latency_ms']['mean']:.0f}ms\n")
                f.write(f"    Median: {m['latency_ms']['median']:.0f}ms\n")
                f.write(f"    Max: {m['latency_ms']['max']:.0f}ms\n")
            
            if m.get('confidence'):
                f.write("\n  Confidence:\n")
                f.write(f"    Mean: {m['confidence']['mean']:.2f}\n")
        
        if stats_results:
            f.write("\n\nSTATISTICAL SIGNIFICANCE (McNemar's Test)\n")
            f.write("-"*40 + "\n")
            for comparison, result in stats_results.items():
                sig_marker = "***" if result['significant'] else "ns"
                f.write(f"\n{comparison}:\n")
                f.write(f"  p-value: {result['p_value']:.4f} {sig_marker}\n")
                if result['significant']:
                    winner = comparison.split(' vs ')[0 if result['m1_better'] else 1]
                    f.write(f"  Significant difference detected ({winner} better)\n")
                f.write(f"  Contingency: both_right={result['both_right']}, "
                       f"m1_right_m2_wrong={result['m1_right_m2_wrong']}, "
                       f"m1_wrong_m2_right={result['m1_wrong_m2_right']}, "
                       f"both_wrong={result['both_wrong']}\n")
        
        f.write("\n\n" + "="*80 + "\n")
        f.write("TASK BREAKDOWN\n")
        f.write("-"*40 + "\n")
        
        task_map = {t['id']: t for t in tasks}
        
        for model in metrics.keys():
            f.write(f"\n{model}:\n")
            for resp in responses.get(model, []):
                task = task_map.get(resp['task_id'])
                if not task:
                    continue
                
                correct = "+" if resp.get('is_equivalent') == task['equivalent'] else "-"
                f.write(f"  Task {resp['task_id']:2d} [{task['difficulty'][:3]}] "
                       f"[{correct}] {task['category'][:25]:25s} "
                       f"conf={resp.get('confidence', 'N/A'):>4s}\n")
        
        f.write("\n" + "="*80 + "\n")
        f.write("End of Report\n")
    
    print(f"Saved: {output_path}")
    return stats_results


def create_all_visualizations(results_dir: str, plots_dir: str):
    """Generate all visualizations and report."""
    os.makedirs(plots_dir, exist_ok=True)
    
    print("Loading results...")
    responses, tasks, metrics = load_results(results_dir)
    
    if not responses:
        print("No results found!")
        return
    
    print("\nGenerating visualizations...")
    
    plot_accuracy_comparison(metrics, os.path.join(plots_dir, "accuracy_overall.png"))
    plot_accuracy_by_difficulty(metrics, os.path.join(plots_dir, "accuracy_by_difficulty.png"))
    plot_equivalence_breakdown(metrics, os.path.join(plots_dir, "equivalence_breakdown.png"))
    plot_latency_comparison(responses, os.path.join(plots_dir, "latency_distribution.png"))
    plot_confidence_calibration(responses, tasks, os.path.join(plots_dir, "confidence_calibration.png"))
    generate_heatmap(responses, tasks, os.path.join(plots_dir, "performance_heatmap.png"))
    
    print("\nGenerating report...")
    generate_report(responses, tasks, metrics, os.path.join(plots_dir, "benchmark_report.txt"))
    
    print("\n" + "="*60)
    print("All visualizations and report generated!")
    print(f"Output directory: {plots_dir}")
    print("="*60)


if __name__ == "__main__":
    import sys
    
    results_dir = sys.argv[1] if len(sys.argv) > 1 else "../results"
    plots_dir = sys.argv[2] if len(sys.argv) > 2 else "../plots"
    
    create_all_visualizations(results_dir, plots_dir)
