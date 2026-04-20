"""
API runner for IREquiv benchmark.
Tests LLMs via OpenAI-compatible API.
"""

import os
import json
import time
import asyncio
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import aiohttp
from tqdm import tqdm

@dataclass
class ModelResponse:
    """Response from a model."""
    task_id: int
    model: str
    answer: str
    reasoning: str
    is_equivalent: Optional[bool]
    confidence: Optional[float]
    latency_ms: float
    tokens_prompt: int
    tokens_completion: int
    error: Optional[str] = None

class APITester:
    """Test models via OpenAI-compatible API."""
    
    SYSTEM_PROMPT = """You are an expert in lambda calculus and interaction nets.
Your task is to determine if two lambda expressions are equivalent (βη-equivalent).

Instructions:
1. Analyze both expressions carefully
2. Consider β-reduction (function application) and η-conversion
3. Determine if they reduce to the same normal form
4. Answer ONLY with a JSON object in this exact format:

{
  "equivalent": true/false,
  "confidence": 0.0-1.0,
  "reasoning": "brief explanation of your analysis"
}

Do not include any other text outside the JSON.
"""

    def __init__(self, api_url: str, api_key: str):
        self.api_url = api_url
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def _create_prompt(self, task) -> str:
        """Create prompt for a task."""
        return f"""Determine if these two lambda expressions are equivalent:

Expression A: {task.expr_a}
Expression B: {task.expr_b}

Are these expressions βη-equivalent (reduce to the same normal form)?

Respond with JSON: {{"equivalent": true/false, "confidence": 0.0-1.0, "reasoning": "..."}}"""
    
    async def test_single(self, task, model: str, session: aiohttp.ClientSession, semaphore: asyncio.Semaphore) -> ModelResponse:
        """Test a single task."""
        async with semaphore:
            start_time = time.time()
            
            payload = {
                "model": model,
                "messages": [
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": self._create_prompt(task)}
                ],
                "temperature": 0.0,
                "max_tokens": 500
            }
            
            try:
                async with session.post(
                    f"{self.api_url}/chat/completions",
                    headers=self.headers,
                    json=payload
                ) as response:
                    
                    latency = (time.time() - start_time) * 1000
                    
                    if response.status != 200:
                        error_text = await response.text()
                        return ModelResponse(
                            task_id=task.id,
                            model=model,
                            answer="",
                            reasoning="",
                            is_equivalent=None,
                            confidence=None,
                            latency_ms=latency,
                            tokens_prompt=0,
                            tokens_completion=0,
                            error=f"HTTP {response.status}: {error_text}"
                        )
                    
                    data = await response.json()
                    
                    # Extract response
                    content = data['choices'][0]['message']['content']
                    usage = data.get('usage', {})
                    
                    # Parse JSON response
                    parsed = self._parse_response(content)
                    
                    return ModelResponse(
                        task_id=task.id,
                        model=model,
                        answer=content,
                        reasoning=parsed.get('reasoning', ''),
                        is_equivalent=parsed.get('equivalent'),
                        confidence=parsed.get('confidence'),
                        latency_ms=latency,
                        tokens_prompt=usage.get('prompt_tokens', 0),
                        tokens_completion=usage.get('completion_tokens', 0)
                    )
                    
            except Exception as e:
                latency = (time.time() - start_time) * 1000
                return ModelResponse(
                    task_id=task.id,
                    model=model,
                    answer="",
                    reasoning="",
                    is_equivalent=None,
                    confidence=None,
                    latency_ms=latency,
                    tokens_prompt=0,
                    tokens_completion=0,
                    error=str(e)
                )
    
    def _parse_response(self, content: str) -> Dict:
        """Parse JSON response from model."""
        try:
            # Try to extract JSON from the response
            # Models sometimes wrap in markdown code blocks
            content = content.strip()
            
            # Remove markdown code blocks if present
            if content.startswith('```json'):
                content = content[7:]
            if content.startswith('```'):
                content = content[3:]
            if content.endswith('```'):
                content = content[:-3]
            
            content = content.strip()
            
            parsed = json.loads(content)
            
            # Normalize fields
            result = {}
            
            # equivalent field
            equiv = parsed.get('equivalent')
            if isinstance(equiv, bool):
                result['equivalent'] = equiv
            elif isinstance(equiv, str):
                result['equivalent'] = equiv.lower() in ('true', 'yes', '1')
            
            # confidence field
            conf = parsed.get('confidence')
            if isinstance(conf, (int, float)):
                result['confidence'] = max(0.0, min(1.0, float(conf)))
            else:
                result['confidence'] = None
            
            # reasoning field
            result['reasoning'] = str(parsed.get('reasoning', ''))[:500]
            
            return result
            
        except json.JSONDecodeError:
            # Try to infer from text
            content_lower = content.lower()
            
            equiv = None
            if '"equivalent": true' in content or 'are equivalent' in content_lower:
                equiv = True
            elif '"equivalent": false' in content or 'are not equivalent' in content_lower:
                equiv = False
            
            return {
                'equivalent': equiv,
                'confidence': None,
                'reasoning': content[:500]
            }
        except Exception as e:
            return {
                'equivalent': None,
                'confidence': None,
                'reasoning': f"Parse error: {e}"
            }
    
    async def test_batch(self, tasks: List, model: str, max_concurrent: int = 5) -> List[ModelResponse]:
        """Test a batch of tasks."""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async with aiohttp.ClientSession() as session:
            # Create progress bar
            pbar = tqdm(total=len(tasks), desc=f"Testing {model}")
            
            async def test_with_progress(task):
                result = await self.test_single(task, model, session, semaphore)
                pbar.update(1)
                return result
            
            results = await asyncio.gather(*[test_with_progress(t) for t in tasks])
            pbar.close()
            
            return results
    
    async def test_all_models(self, tasks: List, models: List[str]) -> Dict[str, List[ModelResponse]]:
        """Test all models on all tasks."""
        results = {}
        for model in models:
            print(f"\n{'='*60}")
            print(f"Testing model: {model}")
            print(f"{'='*60}")
            results[model] = await self.test_batch(tasks, model)
            
            # Brief pause between models
            await asyncio.sleep(1)
        
        return results


def calculate_metrics(responses: List[ModelResponse], tasks: List) -> Dict:
    """Calculate benchmark metrics for a model."""
    # Create task lookup
    task_map = {t.id: t for t in tasks}
    
    # Overall accuracy
    correct = 0
    total = 0
    errors = 0
    
    # By difficulty
    by_difficulty = {}
    
    # By equivalence type
    equivalent_correct = 0
    equivalent_total = 0
    inequivalent_correct = 0
    inequivalent_total = 0
    
    latencies = []
    confidences = []
    
    for resp in responses:
        if resp.error or resp.is_equivalent is None:
            errors += 1
            continue
        
        task = task_map.get(resp.task_id)
        if not task:
            continue
        
        is_correct = resp.is_equivalent == task.equivalent
        
        # Overall
        total += 1
        if is_correct:
            correct += 1
        
        # By difficulty
        diff = task.difficulty.name
        if diff not in by_difficulty:
            by_difficulty[diff] = {'correct': 0, 'total': 0}
        by_difficulty[diff]['total'] += 1
        if is_correct:
            by_difficulty[diff]['correct'] += 1
        
        # By equivalence
        if task.equivalent:
            equivalent_total += 1
            if is_correct:
                equivalent_correct += 1
        else:
            inequivalent_total += 1
            if is_correct:
                inequivalent_correct += 1
        
        # Stats
        latencies.append(resp.latency_ms)
        if resp.confidence is not None:
            confidences.append(resp.confidence)
    
    # Calculate metrics
    metrics = {
        'accuracy': correct / total if total > 0 else 0,
        'total_tasks': total + errors,
        'answered': total,
        'errors': errors,
        'by_difficulty': {
            diff: data['correct'] / data['total'] if data['total'] > 0 else 0
            for diff, data in by_difficulty.items()
        },
        'by_equivalence': {
            'equivalent': equivalent_correct / equivalent_total if equivalent_total > 0 else 0,
            'inequivalent': inequivalent_correct / inequivalent_total if inequivalent_total > 0 else 0
        },
        'latency_ms': {
            'mean': sum(latencies) / len(latencies) if latencies else 0,
            'median': sorted(latencies)[len(latencies)//2] if latencies else 0,
            'max': max(latencies) if latencies else 0,
        },
        'confidence': {
            'mean': sum(confidences) / len(confidences) if confidences else 0,
            'calibration': None  # Would need more analysis
        } if confidences else None
    }
    
    return metrics


def save_results(results: Dict[str, List[ModelResponse]], tasks: List, output_dir: str):
    """Save all results to files."""
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Save raw responses
    for model, responses in results.items():
        model_safe = model.replace('/', '_').replace(':', '_')
        filepath = os.path.join(output_dir, f"{model_safe}_{timestamp}.jsonl")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            for resp in responses:
                f.write(json.dumps(asdict(resp), ensure_ascii=False) + '\n')
    
    # Save tasks
    tasks_file = os.path.join(output_dir, f"tasks_{timestamp}.json")
    with open(tasks_file, 'w', encoding='utf-8') as f:
        json.dump([asdict(t) for t in tasks], f, indent=2, default=str)
    
    # Save metrics summary
    metrics_file = os.path.join(output_dir, f"metrics_{timestamp}.json")
    metrics = {model: calculate_metrics(resps, tasks) for model, resps in results.items()}
    
    with open(metrics_file, 'w', encoding='utf-8') as f:
        json.dump(metrics, f, indent=2)
    
    print(f"\nResults saved to {output_dir}")
    print(f"  - Tasks: {tasks_file}")
    print(f"  - Responses: {len(results)} model files")
    print(f"  - Metrics: {metrics_file}")
    
    return metrics
