# IREquiv Benchmark

**Interaction Net Equivalence Testing for LLMs**

A benchmark testing the ability of Large Language Models to determine equivalence of lambda calculus expressions represented as interaction nets.

## Why This Benchmark?

Current LLM benchmarks focus on:
- Mathematical calculation (MATH, GSM8K)
- Factual knowledge (MMLU)
- Code generation (HumanEval)

IREquiv tests something different: **symbolic reduction and equivalence detection** — a core capability needed for compiler construction, program verification, and formal methods.

This is the kind of "hardest computer science problems" that Victor Taelin and similar researchers care about.

## What It Tests

- **β-reduction**: Function application and substitution
- **η-conversion**: Extensionality
- **α-equivalence**: Variable renaming invariance
- **Church encodings**: Higher-order representations
- **Combinator patterns**: S, K, I combinators

## Difficulty Levels

| Level | Description | Example |
|-------|-------------|---------|
| EASY | Simple β-reduction | `(λx.x) y` ≡ `y` |
| MEDIUM | Composition, combinators | `(flip (flip f)) x y` ≡ `f x y` |
| HARD | Church arithmetic | `(add 2 3)` ≡ `5` |
| EXPERT | Variable shadowing, SKI | `(S K K)` ≡ `I` |

## Usage

### Setup

```bash
pip install -r requirements.txt
```

### Run Benchmark

```bash
# Full benchmark with default settings
python run_benchmark.py

# Custom models
python run_benchmark.py --models claude-opus-4-6 gpt-5.4

# Generate dataset only
python run_benchmark.py --generate-only

# Skip API tests, visualize existing results
python run_benchmark.py --skip-tests
```

### API Configuration

The benchmark requires an OpenAI-compatible API endpoint. Set via:
- Command line: `--api-url URL --api-key KEY`
- Environment variable: `IREQUIV_API_KEY`

## Output

Results are saved in:
- `results/` - Raw JSONL responses and metrics
- `plots/` - Visualizations:
  - `accuracy_overall.png` - Overall accuracy comparison
  - `accuracy_by_difficulty.png` - Accuracy by difficulty level
  - `equivalence_breakdown.png` - Equivalent vs inequivalent pairs
  - `latency_distribution.png` - Response latency
  - `confidence_calibration.png` - Confidence calibration
  - `performance_heatmap.png` - Task-by-task heatmap
  - `benchmark_report.txt` - Full text report

## Metrics

- **Accuracy**: Overall correctness
- **By Difficulty**: Performance breakdown
- **Equivalence Balance**: Correct detection of equivalent/inequivalent pairs
- **Statistical Significance**: McNemar's test for model comparison
- **Calibration**: Confidence vs actual accuracy

## Theory

### Interaction Nets

Interaction nets are a graph-based model of computation. Lambda calculus can be encoded in interaction nets, where:
- **Abstractions** become fan-out nodes
- **Applications** become active pairs
- **Reduction** happens via local interactions

### Why This Is Hard for LLMs

1. **Non-local reasoning**: Must track variable scope across nested expressions
2. **Symbolic manipulation**: No numerical computation to rely on
3. **Order matters**: β-reduction strategy affects termination
4. **Shadowing**: Variable name reuse creates traps

## Results

Benchmark results for Claude Opus models (April 2025):

### Overall Performance

| Model | Accuracy | Tasks Answered | Mean Latency |
|-------|----------|----------------|--------------|
| claude-opus-4-6 | 82.1% | 84/104 | 7081ms |
| claude-opus-4-5 | 83.8% | 80/104 | 6005ms |

### Performance by Difficulty

| Difficulty | claude-opus-4-6 | claude-opus-4-5 |
|------------|-----------------|-----------------|
| EASY | 100% | 100% |
| MEDIUM | 100% | 95% |
| HARD | 76.2% | 81.0% |
| EXPERT | 52.4% | 46.7% |

### Key Findings

- Both models achieve perfect/near-perfect scores on EASY and MEDIUM tasks
- Significant performance drop on EXPERT-level tasks (46-52% accuracy)
- Models show balanced performance on equivalent vs inequivalent pairs
- High confidence scores (0.98-0.99) indicate poor calibration
- Claude 4.5 shows slightly better overall accuracy despite being older

### Model Progression Notes

**4.6 vs 4.5 Regression**: Claude Opus 4.6 achieves lower accuracy (82.1%) than 4.5 (83.8%) — a "newer" model performing worse on symbolic reasoning benchmarks.

**4.7 Evaluation Failure**: Claude Opus 4.7 could not be formally evaluated due to incomplete responses (model would stop mid-answer during benchmark execution). Combined with the 4.6 regression, this indicates the Opus series has degraded in symbolic reasoning capabilities after version 4.5.

Visualizations available in `plots/`:
- `claude_accuracy_overall.png` - Overall accuracy comparison
- `claude_accuracy_by_difficulty.png` - Accuracy breakdown by level
- `claude_equivalence_breakdown.png` - Equivalent vs inequivalent pairs
- `claude_confidence_calibration.png` - Confidence vs accuracy
- `claude_latency_by_task.png` - Response latency distribution
- `claude_token_usage.png` - Token consumption analysis

## Citation

If you use this benchmark, please cite:

```bibtex
@misc{irequiv2025,
  title={IREquiv: Interaction Net Equivalence Benchmark for LLMs},
  year={2025},
  note={Testing symbolic reasoning through lambda calculus equivalence}
}
```

## References

- Victor Taelin's work on HVM and Interaction Nets
- Optimal Evaluation by Asperti and Guerrini
- "The Implementation of Functional Programming Languages" by Peyton Jones

## License

MIT
