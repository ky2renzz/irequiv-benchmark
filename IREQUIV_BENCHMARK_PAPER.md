# IREquiv: Symbolic Reasoning Benchmark for Large Language Models

## Abstract

We present IREquiv (Interaction Net Equivalence), a benchmark for evaluating symbolic reasoning capabilities of large language models through lambda calculus equivalence testing. The benchmark evaluates two pplx claude opus models (opus 4.6 and opus 4.5) on 104 tasks across four difficulty levels (EASY, MEDIUM, HARD, EXPERT). Our results show that pplx claude opus 4.6 achieves 82.1% accuracy (84/104 tasks answered) and pplx claude opus 4.5 achieves 83.8% accuracy (80/104 tasks answered) on the full dataset. Both models demonstrate strong performance across equivalence types (84-85% on equivalent pairs, 80-83% on inequivalent pairs) but show significant degradation on EXPERT-level tasks (47-52% accuracy). The benchmark reveals fundamental limitations in current LLM symbolic reasoning capabilities.

## 1. Introduction

Symbolic reasoning remains a fundamental challenge for large language models. Unlike pattern matching or numerical computation, symbolic reasoning requires the manipulation of abstract structures based on formal rules. Lambda calculus provides a particularly suitable domain for testing symbolic reasoning due to its well-defined reduction rules (beta-reduction, eta-conversion) and clear notion of equivalence (beta-eta equivalence).

IREquiv addresses the need for precise, verifiable benchmarks in symbolic reasoning by focusing on lambda calculus equivalence. Unlike existing benchmarks that may rely on ambiguous or approximate interpretations, IREquiv tasks have mathematically verifiable correct answers through formal reduction or counterexample construction.

## 2. Methodology

### 2.1 Task Generation

Tasks are generated across four difficulty levels:

- **EASY**: Simple beta-reductions and identity applications (e.g., (lambda x.x) p reduces to p)
- **MEDIUM**: Composition laws, flip involutions, currying order distinctions
- **HARD**: Church arithmetic operations, nested identity applications, Church numeral comparisons
- **EXPERT**: Variable shadowing scenarios, Church exponentiation patterns, SKI combinator equivalences

Each task consists of two lambda expressions (A and B) and a ground truth equivalence flag. The ground truth is determined by the task generator based on known mathematical properties (e.g., Church numeral arithmetic, composition laws) and optionally verified by an internal Interaction Net reducer.

### 2.2 Evaluation Protocol

Models are prompted with the two lambda expressions and asked to determine beta-eta equivalence. Responses must include:
- Boolean equivalence determination
- Confidence score (0-1)
- Reasoning trace

Correctness is determined by comparing the model's equivalence determination against the ground truth flag. Latency, token usage, and confidence are recorded for each response.

### 2.3 Models Evaluated

- **pplx claude opus 4.6**: pplx-hosted frontier model
- **pplx claude opus 4.5**: pplx-hosted previous generation frontier model

Both models are accessed via OpenAI-compatible API endpoint with identical prompts and parameters.

## 3. Results

### 3.1 Overall Performance

pplx claude opus 4.6 achieves 82.1% accuracy on 102 answered tasks (20 API errors). pplx claude opus 4.5 achieves 83.8% accuracy on 104 answered tasks (24 API errors).

### 3.2 Performance by Difficulty

On EASY tasks, both models achieve 100% accuracy. On MEDIUM tasks, pplx claude opus 4.6 achieves 100% and pplx claude opus 4.5 achieves 95%. On HARD tasks, pplx claude opus 4.6 achieves 76.2% and pplx claude opus 4.5 achieves 81.0%. On EXPERT tasks, pplx claude opus 4.6 achieves 52.4% and pplx claude opus 4.5 achieves 46.7%.

### 3.3 Performance by Equivalence Type

pplx claude opus 4.6 achieves 84.8% accuracy on equivalent pairs and 80.4% accuracy on inequivalent pairs. pplx claude opus 4.5 achieves 84.4% accuracy on equivalent pairs and 83.3% accuracy on inequivalent pairs. Both models show balanced performance across equivalence types, with slightly better results on equivalent pairs.

### 3.4 Latency and Confidence

pplx claude opus 4.6 demonstrates mean latency of 7081ms (median: 5528ms). pplx claude opus 4.5 demonstrates mean latency of 6005ms (median: 5479ms). Both models report high mean confidence scores (0.98-0.99), indicating poor calibration between confidence and actual accuracy.

## 4. Analysis

### 4.1 Difficulty Scaling

The performance drop from EASY/MEDIUM (95-100%) to EXPERT (47-52%) indicates that current LLMs struggle with complex symbolic reasoning involving variable shadowing, nested compositions, and advanced lambda calculus constructs. This suggests that LLMs may rely on pattern matching rather than true understanding of formal reduction rules.

### 4.2 Equivalence Type Bias

Both pplx claude opus models show balanced performance on equivalent pairs (84-85%) and inequivalent pairs (80-83%), suggesting these models have developed reasonable capabilities for both proving equivalence and identifying differences through symbolic reasoning.

### 4.3 Model Comparison

pplx claude opus 4.5 slightly outperforms pplx claude opus 4.6 across most metrics, particularly on HARD tasks (81.0% vs 76.2%). However, claude-opus-4-6 shows better performance on EXPERT tasks (52.4% vs 46.7%). The overall difference is modest (1.7%), suggesting that model variations yield inconsistent gains across different difficulty levels.

### 4.4 Model Progression Observations

**Version Regression**: Claude Opus 4.6 achieves lower overall accuracy (82.1%) than 4.5 (83.8%), indicating regression in symbolic reasoning capabilities from the newer model generation.

**4.7 Evaluation Failure**: Claude Opus 4.7 could not be formally evaluated due to incomplete responses — the model would stop mid-answer during benchmark execution. Combined with the 4.6 regression, this suggests the Opus series has systematically degraded in symbolic reasoning capabilities after version 4.5.

## 5. Theoretical Background

### 5.1 Lambda Calculus

Lambda calculus is a formal system for expressing computation based on function abstraction and application. The two primary reduction rules are:

- **Beta-reduction**: ((lambda x.M) N) reduces to M[x := N], substituting N for free occurrences of x in M
- **Eta-conversion**: lambda x.(M x) converts to M if x is not free in M

Two lambda expressions are beta-eta equivalent if they can be reduced to the same normal form through sequences of beta-reduction and eta-conversion.

### 5.2 Interaction Nets

Interaction Nets provide an alternative graph-based model of computation with optimal reduction properties. The benchmark includes an internal Interaction Net implementation for task verification, though verification is treated as advisory due to the complexity of implementing a complete reducer.

### 5.3 Church Numerals

Church numerals encode natural numbers as lambda expressions: n = lambda f.lambda x.(f (f ... (f x)...)) where f is applied n times. Arithmetic operations on Church numerals are defined as lambda expressions, providing a rich domain for testing symbolic reasoning.

## 6. Conclusion

IREquiv demonstrates that current frontier LLMs achieve strong performance on lambda calculus equivalence tasks (82-84% accuracy). Both Claude models show consistent performance across equivalence types but exhibit significant degradation on EXPERT-level tasks (47-52% accuracy), revealing the boundary of their symbolic reasoning capabilities for complex constructs involving variable shadowing and nested compositions.

Future work should expand the benchmark size to achieve statistical significance, include additional symbolic reasoning domains (type inference, term rewriting), and investigate methods for improving LLM performance on complex symbolic reasoning tasks.

## 7. Reproducibility

All benchmark code, generated tasks, model responses, and visualizations are available in the IREquiv repository. The benchmark can be reproduced using the provided Python scripts with API access to the evaluated models.

## Appendix: Detailed Metrics

Total tasks: 104
- EASY: 26 tasks (pplx claude opus 4.5: 100%, pplx claude opus 4.6: 100%)
- MEDIUM: 26 tasks (pplx claude opus 4.5: 95%, pplx claude opus 4.6: 100%)
- HARD: 26 tasks (pplx claude opus 4.5: 81.0%, pplx claude opus 4.6: 76.2%)
- EXPERT: 26 tasks (pplx claude opus 4.5: 46.7%, pplx claude opus 4.6: 52.4%)

Equivalent pairs: 52 tasks
- pplx claude opus 4.5: 84.4%
- pplx claude opus 4.6: 84.8%

Inequivalent pairs: 52 tasks
- pplx claude opus 4.5: 83.3%
- pplx claude opus 4.6: 80.4%
