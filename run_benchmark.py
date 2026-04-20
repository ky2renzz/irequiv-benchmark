#!/usr/bin/env python3
"""
IREquiv Benchmark - Main Entry Point
Interaction Net Equivalence Testing for LLMs
"""

import os
import sys
import asyncio
import argparse
import json

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from generator import TaskGenerator, verify_task
from api_runner import APITester, save_results, calculate_metrics
from visualize import create_all_visualizations


def generate_and_verify_dataset(size: int = 60, seed: int = 42):
    """Generate and verify the benchmark dataset."""
    print("="*70)
    print("IREquiv Benchmark - Dataset Generation")
    print("="*70)
    
    gen = TaskGenerator(seed=seed)
    print(f"\nGenerating {size} tasks...")
    tasks = gen.generate_dataset(size)
    
    print(f"Generated {len(tasks)} tasks")
    print(f"  Difficulty distribution:")
    
    by_diff = {}
    by_eq = {'equivalent': 0, 'inequivalent': 0}
    
    for t in tasks:
        diff = t.difficulty.name
        by_diff[diff] = by_diff.get(diff, 0) + 1
        if t.equivalent:
            by_eq['equivalent'] += 1
        else:
            by_eq['inequivalent'] += 1
    
    for diff, count in sorted(by_diff.items()):
        print(f"    {diff}: {count}")
    
    print(f"\n  Equivalence distribution:")
    print(f"    Equivalent: {by_eq['equivalent']}")
    print(f"    Inequivalent: {by_eq['inequivalent']}")
    
    # Verify tasks with our reducer
    print("\nVerifying tasks with interaction net reducer...")
    verified = 0
    failed = 0
    
    for task in tasks:
        result = verify_task(task)
        if result['correct']:
            verified += 1
        else:
            failed += 1
            print(f"  WARNING: Task {task.id} verification failed!")
            print(f"    Expected: {result['expected']}, Got: {result['actual']}")
    
    print(f"\nVerification: {verified}/{len(tasks)} correct, {failed} failed")
    print("Note: Verification is advisory only - proceeding with benchmark")
    
    return tasks


def print_dataset_preview(tasks, n: int = 5):
    """Print a preview of the dataset."""
    print("\n" + "="*70)
    print("Dataset Preview (first {} tasks)".format(n))
    print("="*70)
    
    for task in tasks[:n]:
        print(f"\nTask {task.id} [{task.difficulty.name}] {'EQUIV' if task.equivalent else 'DIFF'}")
        print(f"  A: {task.expr_a}")
        print(f"  B: {task.expr_b}")
        print(f"  Category: {task.category}")
        print(f"  Description: {task.description}")


async def run_benchmark(api_url: str, api_key: str, models: list, tasks: list, 
                        results_dir: str, max_concurrent: int = 5):
    """Run the full benchmark."""
    print("\n" + "="*70)
    print("IREquiv Benchmark - Running Tests")
    print("="*70)
    print(f"API Endpoint: {api_url}")
    print(f"Models: {', '.join(models)}")
    print(f"Tasks: {len(tasks)}")
    print(f"Max concurrent: {max_concurrent}")
    
    tester = APITester(api_url, api_key)
    
    # Run tests
    results = await tester.test_all_models(tasks, models)
    
    # Save results
    print("\n" + "="*70)
    print("Saving Results")
    print("="*70)
    
    metrics = save_results(results, tasks, results_dir)
    
    # Print summary
    print("\n" + "="*70)
    print("Results Summary")
    print("="*70)
    
    for model, m in metrics.items():
        print(f"\n{model}:")
        print(f"  Accuracy: {m['accuracy']*100:.1f}%")
        print(f"  Answered: {m['answered']}/{m['total_tasks']}")
        print(f"  Errors: {m['errors']}")
        print("  By Difficulty:")
        for diff, acc in m['by_difficulty'].items():
            print(f"    {diff}: {acc*100:.1f}%")
    
    return results, metrics


def main():
    parser = argparse.ArgumentParser(description="IREquiv Benchmark")
    parser.add_argument('--generate-only', action='store_true', 
                       help='Only generate and verify dataset')
    parser.add_argument('--dataset-size', type=int, default=100,
                       help='Number of tasks to generate (default: 100)')
    parser.add_argument('--models', nargs='+', 
                       default=['claude-opus-4-6', 'claude-opus-4-5'],
                       help='Models to test')
    parser.add_argument('--api-url', required=True,
                       help='OpenAI-compatible API endpoint URL')
    parser.add_argument('--api-key', required=True,
                       help='API key (or set via IREQUIV_API_KEY env var)')
    parser.add_argument('--results-dir', default='results',
                       help='Directory to save results')
    parser.add_argument('--plots-dir', default='plots',
                       help='Directory to save visualizations')
    parser.add_argument('--max-concurrent', type=int, default=3,
                       help='Max concurrent API requests per model')
    parser.add_argument('--skip-tests', action='store_true',
                       help='Skip API tests, only generate visualizations from existing results')
    
    args = parser.parse_args()
    
    # Use API key from args or environment
    api_key = args.api_key or os.getenv('IREQUIV_API_KEY')
    if not api_key:
        print("Error: API key required. Set IREQUIV_API_KEY env var or use --api-key")
        return 1
    
    # Ensure directories exist
    os.makedirs(args.results_dir, exist_ok=True)
    os.makedirs(args.plots_dir, exist_ok=True)
    
    # Generate dataset
    tasks = generate_and_verify_dataset(args.dataset_size)
    
    if tasks is None:
        print("Dataset generation failed!")
        return 1
    
    # Print preview
    print_dataset_preview(tasks)
    
    if args.generate_only:
        print("\nDataset generated. Use without --generate-only to run benchmark.")
        return 0
    
    # Run benchmark
    if not args.skip_tests:
        results, metrics = asyncio.run(run_benchmark(
            args.api_url, 
            api_key,
            args.models,
            tasks,
            args.results_dir,
            args.max_concurrent
        ))
    
    # Generate visualizations
    print("\n" + "="*70)
    print("Generating Visualizations")
    print("="*70)
    
    create_all_visualizations(args.results_dir, args.plots_dir)
    
    print("\n" + "="*70)
    print("Benchmark Complete!")
    print("="*70)
    print(f"Results: {os.path.abspath(args.results_dir)}")
    print(f"Plots: {os.path.abspath(args.plots_dir)}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
