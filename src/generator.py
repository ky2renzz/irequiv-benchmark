"""
Task generator for IREquiv benchmark.
Generates pairs of lambda expressions with controlled equivalence.
"""

import random
from typing import Tuple, List, Optional
from dataclasses import dataclass
from enum import Enum

class Difficulty(Enum):
    EASY = 1      # Simple β-reduction
    MEDIUM = 2    # Higher-order functions, combinators
    HARD = 3      # Recursion, Y-combinator patterns
    EXPERT = 4    # Church numerals, complex encodings

@dataclass
class Task:
    """A single benchmark task."""
    id: int
    expr_a: str
    expr_b: str
    equivalent: bool
    difficulty: Difficulty
    reduction_steps: int  # Steps to normalize
    category: str
    description: str

class LambdaGenerator:
    """Generator for lambda calculus expressions."""
    
    VAR_NAMES = ['x', 'y', 'z', 'w', 'a', 'b', 'c', 'f', 'g', 'h', 'n', 'm', 'p', 'q']
    
    def __init__(self, seed: Optional[int] = None):
        if seed is not None:
            random.seed(seed)
    
    def var(self, exclude: List[str] = None) -> str:
        """Generate a fresh variable name."""
        exclude = exclude or []
        available = [v for v in self.VAR_NAMES if v not in exclude]
        return random.choice(available) if available else 'x'
    
    def identity(self) -> str:
        """λx.x"""
        v = self.var()
        return f"λ{v}.{v}"
    
    def constant(self) -> str:
        """λx.λy.x (K combinator)"""
        x, y = self.var(), self.var(['x'])
        return f"λ{x}.λ{y}.{x}"
    
    def fst(self) -> str:
        """First projection."""
        return self.constant()
    
    def snd(self) -> str:
        """λx.λy.y (K* combinator)"""
        x, y = self.var(), self.var(['x'])
        return f"λ{x}.λ{y}.{y}"
    
    def compose(self) -> str:
        """λf.λg.λx.f (g x)"""
        f, g, x = self.var(), self.var(['f']), self.var(['f', 'g'])
        return f"λ{f}.λ{g}.λ{x}.({f} ({g} {x}))"
    
    def flip(self) -> str:
        """λf.λx.λy.f y x"""
        f, x, y = self.var(), self.var(['f']), self.var(['f', 'x'])
        return f"λ{f}.λ{x}.λ{y}.(({f} {y}) {x})"
    
    def church_numeral(self, n: int) -> str:
        """Generate Church numeral for n."""
        if n == 0:
            f, x = self.var(), self.var(['f'])
            return f"λ{f}.λ{x}.{x}"
        
        f, x = self.var(), self.var(['f'])
        body = x
        for _ in range(n):
            body = f"({f} {body})"
        return f"λ{f}.λ{x}.{body}"
    
    def church_succ(self) -> str:
        """Church successor: λn.λf.λx.f (n f x)"""
        n, f, x = self.var(), self.var(['n']), self.var(['n', 'f'])
        return f"λ{n}.λ{f}.λ{x}.({f} (({n} {f}) {x}))"
    
    def church_add(self) -> str:
        """Church addition: λm.λn.λf.λx.m f (n f x)"""
        m, n, f, x = self.var(), self.var(['m']), self.var(['m', 'n']), self.var(['m', 'n', 'f'])
        return f"λ{m}.λ{n}.λ{f}.λ{x}.(({m} {f}) (({n} {f}) {x}))"
    
    def church_mul(self) -> str:
        """Church multiplication: λm.λn.λf.m (n f)"""
        m, n, f = self.var(), self.var(['m']), self.var(['m', 'n'])
        return f"λ{m}.λ{n}.λ{f}.({m} ({n} {f}))"
    
    def apply(self, f: str, x: str) -> str:
        """Apply f to x."""
        return f"({f} {x})"
    
    def abstract(self, var: str, body: str) -> str:
        """Create abstraction."""
        return f"λ{var}.{body}"

class TaskGenerator:
    """Generator for benchmark tasks."""
    
    def __init__(self, seed: int = 42):
        self.gen = LambdaGenerator(seed)
        self.task_id = 0
    
    def next_id(self) -> int:
        self.task_id += 1
        return self.task_id
    
    # ============== EASY TASKS ==============
    
    def easy_beta_simple(self) -> Task:
        """Simple β-reduction: (λx.x) y → y"""
        x, y = self.gen.var(), self.gen.var(['x'])
        expr_a = f"((λ{x}.{x}) {y})"
        expr_b = y
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.EASY,
            reduction_steps=1,
            category="beta_reduction",
            description="Simple identity application"
        )
    
    def easy_beta_chain(self) -> Task:
        """Chain of β-reductions."""
        x, y, z = self.gen.var(), self.gen.var(['x']), self.gen.var(['x', 'y'])
        expr_a = f"(((λ{x}.λ{y}.{x}) {z}) {y})"
        expr_b = z
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.EASY,
            reduction_steps=2,
            category="beta_chain",
            description="K combinator application"
        )
    
    def easy_not_equivalent(self) -> Task:
        """Non-equivalent simple expressions."""
        x, y = self.gen.var(), self.gen.var(['x'])
        expr_a = f"(λ{x}.{x})"
        expr_b = f"(λ{x}.λ{y}.{x})"
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=False,
            difficulty=Difficulty.EASY,
            reduction_steps=0,
            category="inequivalent",
            description="Identity vs constant function"
        )
    
    def easy_eta_expansion(self) -> Task:
        """η-expansion equivalence: f ≡ λx.f x"""
        f = self.gen.var()
        x = self.gen.var([f])
        expr_a = f
        expr_b = f"λ{x}.({f} {x})"
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.EASY,
            reduction_steps=0,
            category="eta_conversion",
            description="η-equivalence"
        )
    
    # ============== MEDIUM TASKS ==============
    
    def medium_compose_apply(self) -> Task:
        """Composition application."""
        f = self.gen.church_succ()
        g = self.gen.identity()
        compose = self.gen.compose()
        expr_a = self.gen.apply(compose, f)
        expr_a = self.gen.apply(expr_a, g)
        
        # Should be equivalent to just f (since g is identity)
        expr_b = f
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.MEDIUM,
            reduction_steps=4,
            category="composition",
            description="Compose with identity cancels"
        )
    
    def medium_flip_twice(self) -> Task:
        """Flip applied twice returns original."""
        f = self.gen.var()
        x = self.gen.var([f])
        y = self.gen.var([f, x])
        
        flip = self.gen.flip()
        flip_flip = f"({flip} ({flip} {f}))"
        
        expr_a = f"(({flip_flip} {x}) {y})"
        expr_b = f"(({f} {x}) {y})"
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.MEDIUM,
            reduction_steps=6,
            category="flip_involution",
            description="Flip is an involution"
        )
    
    def medium_not_equivalent_order(self) -> Task:
        """Non-equivalent due to order."""
        f, g = self.gen.var(), self.gen.var(['f'])
        x = self.gen.var(['f', 'g'])
        
        expr_a = f"(({f} {g}) {x})"
        expr_b = f"(({f} {x}) {g})"
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=False,
            difficulty=Difficulty.MEDIUM,
            reduction_steps=0,
            category="inequivalent_order",
            description="Different application order"
        )
    
    def medium_currying(self) -> Task:
        """Currying equivalence."""
        x, y, z = self.gen.var(), self.gen.var(['x']), self.gen.var(['x', 'y'])
        
        expr_a = f"λ{x}.λ{y}.(({x} {y}) {z})"
        expr_b = f"λ{x}.(({x} {z}) {y})"
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=False,
            difficulty=Difficulty.MEDIUM,
            reduction_steps=0,
            category="inequivalent_curry",
            description="Different currying order"
        )
    
    # ============== HARD TASKS ==============
    
    def hard_church_add(self) -> Task:
        """Church addition equivalence."""
        add = self.gen.church_add()
        two = self.gen.church_numeral(2)
        three = self.gen.church_numeral(3)
        five = self.gen.church_numeral(5)
        
        expr_a = f"(({add} {two}) {three})"
        expr_b = five
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.HARD,
            reduction_steps=12,
            category="church_arithmetic",
            description="2 + 3 = 5 in Church numerals"
        )
    
    def hard_church_mul(self) -> Task:
        """Church multiplication equivalence."""
        mul = self.gen.church_mul()
        two = self.gen.church_numeral(2)
        three = self.gen.church_numeral(3)
        six = self.gen.church_numeral(6)
        
        expr_a = f"(({mul} {two}) {three})"
        expr_b = six
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.HARD,
            reduction_steps=15,
            category="church_arithmetic",
            description="2 × 3 = 6 in Church numerals"
        )
    
    def hard_church_inequivalent(self) -> Task:
        """Non-equivalent Church numerals."""
        two = self.gen.church_numeral(2)
        three = self.gen.church_numeral(3)
        
        return Task(
            id=self.next_id(),
            expr_a=two,
            expr_b=three,
            equivalent=False,
            difficulty=Difficulty.HARD,
            reduction_steps=0,
            category="church_inequivalent",
            description="2 ≠ 3 in Church numerals"
        )
    
    def hard_nested_reduction(self) -> Task:
        """Deeply nested reduction."""
        i = self.gen.identity()
        
        # Apply identity 5 times nested
        expr = "z"
        for _ in range(5):
            expr = f"({i} {expr})"
        
        expr_a = expr
        expr_b = "z"
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.HARD,
            reduction_steps=5,
            category="nested_identity",
            description="Nested identity applications collapse"
        )
    
    # ============== EXPERT TASKS ==============
    
    def expert_church_exp(self) -> Task:
        """Church exponentiation via repeated multiplication."""
        mul = self.gen.church_mul()
        two = self.gen.church_numeral(2)
        three = self.gen.church_numeral(3)
        
        # 2^3 = 8
        # Represented as: 3 mul 2 = 2^(3) in Church
        # Actually: 2^3 means apply multiplication 3 times
        
        eight = self.gen.church_numeral(8)
        
        # exp m n = n m
        # So 2^3 = 3 2
        expr_a = f"({three} {two})"
        expr_b = eight
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=False,  # Actually this is a trick!
            difficulty=Difficulty.EXPERT,
            reduction_steps=20,
            category="church_exponentiation",
            description="Church exponentiation pattern (trick question)"
        )
    
    def expert_combinator_equivalence(self) -> Task:
        """S K I combinators equivalence."""
        # S = λf.λg.λx.f x (g x)
        f, g, x = self.gen.var(), self.gen.var(['f']), self.gen.var(['f', 'g'])
        s = f"λ{f}.λ{g}.λ{x}.(({f} {x}) ({g} {x}))"
        
        # K = λx.λy.x
        x2, y = self.gen.var(), self.gen.var(['x'])
        k = f"λ{x2}.λ{y}.{x2}"
        
        # I = S K K
        i1 = f"(({s} {k}) {k})"
        i2 = self.gen.identity()
        
        return Task(
            id=self.next_id(),
            expr_a=i1,
            expr_b=i2,
            equivalent=True,
            difficulty=Difficulty.EXPERT,
            reduction_steps=8,
            category="ski_combinators",
            description="I = S K K combinator equivalence"
        )
    
    def expert_shadowing_trap(self) -> Task:
        """Variable shadowing trap."""
        x = self.gen.var()
        # λx.(λx.x) x — inner x shadows outer
        expr_a = f"λ{x}.((λ{x}.{x}) {x})"
        expr_b = f"λ{x}.{x}"  # Simplifies to identity
        
        return Task(
            id=self.next_id(),
            expr_a=expr_a,
            expr_b=expr_b,
            equivalent=True,
            difficulty=Difficulty.EXPERT,
            reduction_steps=2,
            category="variable_shadowing",
            description="Variable shadowing handling"
        )
    
    # ============== GENERATION ==============
    
    def generate_batch(self, n_per_difficulty: int = 5) -> List[Task]:
        """Generate a balanced batch of tasks."""
        tasks = []
        
        generators = {
            Difficulty.EASY: [
                self.easy_beta_simple,
                self.easy_beta_chain,
                self.easy_not_equivalent,
                self.easy_eta_expansion,
            ],
            Difficulty.MEDIUM: [
                self.medium_compose_apply,
                self.medium_flip_twice,
                self.medium_not_equivalent_order,
                self.medium_currying,
            ],
            Difficulty.HARD: [
                self.hard_church_add,
                self.hard_church_mul,
                self.hard_church_inequivalent,
                self.hard_nested_reduction,
            ],
            Difficulty.EXPERT: [
                self.expert_church_exp,
                self.expert_combinator_equivalence,
                self.expert_shadowing_trap,
            ]
        }
        
        for diff, gens in generators.items():
            for _ in range(n_per_difficulty):
                gen = random.choice(gens)
                tasks.append(gen())
        
        random.shuffle(tasks)
        return tasks
    
    def generate_dataset(self, total_size: int = 60) -> List[Task]:
        """Generate full benchmark dataset."""
        # Balance: 20% EASY, 30% MEDIUM, 30% HARD, 20% EXPERT
        # 50% equivalent, 50% not equivalent in each category
        
        per_diff = total_size // 4
        
        easy_eq = self._generate_n(Difficulty.EASY, True, per_diff // 2)
        easy_neq = self._generate_n(Difficulty.EASY, False, per_diff // 2)
        
        med_eq = self._generate_n(Difficulty.MEDIUM, True, per_diff // 2 + 2)
        med_neq = self._generate_n(Difficulty.MEDIUM, False, per_diff // 2 + 2)
        
        hard_eq = self._generate_n(Difficulty.HARD, True, per_diff // 2 + 2)
        hard_neq = self._generate_n(Difficulty.HARD, False, per_diff // 2 + 2)
        
        expert_eq = self._generate_n(Difficulty.EXPERT, True, per_diff // 2)
        expert_neq = self._generate_n(Difficulty.EXPERT, False, per_diff // 2)
        
        all_tasks = easy_eq + easy_neq + med_eq + med_neq + hard_eq + hard_neq + expert_eq + expert_neq
        random.shuffle(all_tasks)
        
        # Reassign IDs
        for i, task in enumerate(all_tasks):
            task.id = i + 1
        
        return all_tasks
    
    def _generate_n(self, diff: Difficulty, equivalent: bool, n: int) -> List[Task]:
        """Generate n tasks with given difficulty and equivalence."""
        tasks = []
        attempts = 0
        max_attempts = n * 10
        
        while len(tasks) < n and attempts < max_attempts:
            attempts += 1
            
            # Generate a batch and filter
            batch = self.generate_batch(10)
            for task in batch:
                if task.difficulty == diff and task.equivalent == equivalent:
                    tasks.append(task)
                    if len(tasks) >= n:
                        break
        
        return tasks[:n]


def verify_task(task: Task) -> dict:
    """Verify a task using the interaction net reducer."""
    from interaction_net import are_equivalent, normalize
    
    try:
        result = are_equivalent(task.expr_a, task.expr_b, max_steps=100)
        norm_a = normalize(task.expr_a, max_steps=100)
        norm_b = normalize(task.expr_b, max_steps=100)
        
        return {
            'task_id': task.id,
            'expected': task.equivalent,
            'actual': result,
            'correct': result == task.equivalent,
            'norm_a': norm_a,
            'norm_b': norm_b,
        }
    except Exception as e:
        return {
            'task_id': task.id,
            'expected': task.equivalent,
            'actual': None,
            'correct': False,
            'error': str(e),
        }
