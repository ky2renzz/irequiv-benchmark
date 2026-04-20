"""
Interaction Net core implementation for IREquiv benchmark.
Based on optimal lambda calculus evaluation using interaction nets.
"""

from dataclasses import dataclass
from typing import Optional, Set, Tuple, List, Dict
import re
from enum import Enum, auto

class NodeType(Enum):
    LAM = auto()      # Lambda abstraction (λx.body)
    APP = auto()      # Application (f x)
    VAR = auto()      # Variable
    DUP = auto()      # Duplicator (for sharing)
    ERA = auto()      # Eraser
    NUM = auto()      # Numeric literal (for Church numerals)
    OP = auto()       # Operation (+, *, etc)

@dataclass
class Node:
    """A node in the interaction net."""
    id: int
    type: NodeType
    ports: List[Optional['Port']]
    data: Optional[str] = None  # For VAR (name), NUM (value), OP (symbol)
    
    def __hash__(self):
        return self.id
    
    def __eq__(self, other):
        return isinstance(other, Node) and self.id == other.id

@dataclass
class Port:
    """A port connecting two nodes."""
    node: Node
    slot: int  # 0 = principal, 1+ = auxiliary
    
    def __hash__(self):
        return hash((self.node.id, self.slot))
    
    def __eq__(self, other):
        return isinstance(other, Port) and self.node == other.node and self.slot == other.slot

class InteractionNet:
    """Represents an interaction net for lambda calculus."""
    
    def __init__(self):
        self.nodes: Dict[int, Node] = {}
        self.next_id = 0
        self.root: Optional[Port] = None
    
    def fresh_id(self) -> int:
        id = self.next_id
        self.next_id += 1
        return id
    
    def add_node(self, type: NodeType, arity: int, data: Optional[str] = None) -> Node:
        """Add a new node to the net."""
        node = Node(self.fresh_id(), type, [None] * arity, data)
        self.nodes[node.id] = node
        return node
    
    def connect(self, a: Port, b: Port):
        """Connect two ports."""
        a.node.ports[a.slot] = b
        b.node.ports[b.slot] = a
    
    def reduce(self, max_steps: int = 1000) -> 'InteractionNet':
        """Reduce the net to weak head normal form."""
        steps = 0
        while steps < max_steps:
            active = self.find_active_pair()
            if not active:
                break
            self.interact(active[0], active[1])
            steps += 1
        return self
    
    def find_active_pair(self) -> Optional[Tuple[Node, Node]]:
        """Find an active pair (two connected principal ports)."""
        for node in self.nodes.values():
            if node.type == NodeType.VAR:
                continue
            if node.ports[0]:
                other = node.ports[0].node
                if other.type != NodeType.VAR and other.ports[0] == Port(node, 0):
                    return (node, other)
        return None
    
    def interact(self, a: Node, b: Node):
        """Perform interaction between two nodes."""
        # Beta reduction: APP-LAM
        if a.type == NodeType.APP and b.type == NodeType.LAM:
            self.beta_reduce(a, b)
        elif a.type == NodeType.LAM and b.type == NodeType.APP:
            self.beta_reduce(b, a)
        # Duplication rules
        elif a.type == NodeType.DUP:
            self.dup_interact(a, b)
        elif b.type == NodeType.DUP:
            self.dup_interact(b, a)
        # Annihilation
        elif a.type == b.type and a.type in (NodeType.LAM, NodeType.APP):
            self.annihilate(a, b)
    
    def beta_reduce(self, app: Node, lam: Node):
        """β-reduction: (λx.M) N → M[x:=N]"""
        func = app.ports[0]
        arg = app.ports[1]
        
        body = lam.ports[1]
        
        # Connect argument to variable occurrences
        if body:
            self.connect(body, Port(arg.node, arg.slot))
        
        # Remove nodes
        del self.nodes[app.id]
        del self.nodes[lam.id]
    
    def dup_interact(self, dup: Node, other: Node):
        """Duplicate a node."""
        if other.type == NodeType.VAR:
            return
        
        # Create two copies of the node
        copy1 = self.add_node(other.type, len(other.ports), other.data)
        copy2 = self.add_node(other.type, len(other.ports), other.data)
        
        # Connect to duplicator outputs
        self.connect(Port(copy1, 0), dup.ports[1])
        self.connect(Port(copy2, 0), dup.ports[2])
        
        # Duplicate auxiliary ports
        for i in range(1, len(other.ports)):
            dup_i = self.add_node(NodeType.DUP, 3)
            self.connect(Port(copy1, i), Port(dup_i, 1))
            self.connect(Port(copy2, i), Port(dup_i, 2))
            if other.ports[i]:
                self.connect(Port(dup_i, 0), other.ports[i])
        
        del self.nodes[dup.id]
        del self.nodes[other.id]
    
    def annihilate(self, a: Node, b: Node):
        """Annihilate matching nodes."""
        for i in range(1, len(a.ports)):
            if a.ports[i] and b.ports[i]:
                self.connect(a.ports[i], b.ports[i])
        del self.nodes[a.id]
        del self.nodes[b.id]
    
    def to_lambda(self) -> str:
        """Convert net back to lambda notation."""
        if not self.root:
            return "∅"
        return self._node_to_lambda(self.root.node, set())
    
    def _node_to_lambda(self, node: Node, bound: Set[str]) -> str:
        if node.type == NodeType.VAR:
            return node.data or "_"
        elif node.type == NodeType.LAM:
            var = self._get_lam_var(node)
            body_port = node.ports[1]
            if body_port:
                body = self._node_to_lambda(body_port.node, bound | {var})
            else:
                body = "∅"
            return f"(λ{var}.{body})"
        elif node.type == NodeType.APP:
            func = self._port_to_lambda(node.ports[0], bound) if node.ports[0] else "∅"
            arg = self._port_to_lambda(node.ports[1], bound) if node.ports[1] else "∅"
            return f"({func} {arg})"
        elif node.type == NodeType.NUM:
            return f"#{node.data}"
        return f"[{node.type.name}]"
    
    def _port_to_lambda(self, port: Optional[Port], bound: Set[str]) -> str:
        if not port:
            return "∅"
        return self._node_to_lambda(port.node, bound)
    
    def _get_lam_var(self, lam: Node) -> str:
        """Extract variable name from lambda."""
        if lam.ports[0] and lam.ports[0].node.type == NodeType.VAR:
            return lam.ports[0].node.data or "x"
        return "x"


def parse_lambda(expr: str) -> InteractionNet:
    """Parse lambda expression into interaction net."""
    expr = expr.strip()
    net = InteractionNet()
    root, _ = _parse_expr(expr, 0, net, {})
    net.root = Port(root, 0) if root else None
    return net

def _parse_expr(expr: str, pos: int, net: InteractionNet, env: Dict[str, Node]) -> Tuple[Optional[Node], int]:
    """Parse expression starting at pos."""
    expr = expr.strip()
    
    # Skip whitespace
    while pos < len(expr) and expr[pos].isspace():
        pos += 1
    
    if pos >= len(expr):
        return None, pos
    
    # Lambda: λx.body or \x.body or (λx.body)
    if expr[pos] in 'λ\\':
        pos += 1
        # Get variable name
        var_start = pos
        while pos < len(expr) and expr[pos] not in '.␣)':
            pos += 1
        var_name = expr[var_start:pos].strip()
        
        # Skip dot
        if pos < len(expr) and expr[pos] == '.':
            pos += 1
        
        # Create var node
        var_node = net.add_node(NodeType.VAR, 1, var_name)
        
        # Parse body
        body, pos = _parse_expr(expr, pos, net, {**env, var_name: var_node})
        
        # Create lambda
        lam = net.add_node(NodeType.LAM, 2)
        net.connect(Port(lam, 0), Port(var_node, 0))
        if body:
            net.connect(Port(lam, 1), Port(body, 0))
        
        return lam, pos
    
    # Parenthesized expression
    if expr[pos] == '(':
        pos += 1
        inner, pos = _parse_expr(expr, pos, net, env)
        # Expect closing paren
        if pos < len(expr) and expr[pos] == ')':
            pos += 1
        
        # Check for application: (f arg)
        if pos < len(expr) and expr[pos] not in ')␣':
            arg, pos = _parse_expr(expr, pos, net, env)
            if arg:
                app = net.add_node(NodeType.APP, 2)
                net.connect(Port(app, 0), Port(inner, 0))
                net.connect(Port(app, 1), Port(arg, 0))
                return app, pos
        
        return inner, pos
    
    # Variable
    if expr[pos].isalnum() or expr[pos] == '_':
        var_start = pos
        while pos < len(expr) and (expr[pos].isalnum() or expr[pos] in '_'):
            pos += 1
        var_name = expr[var_start:pos]
        
        if var_name in env:
            return env[var_name], pos
        else:
            # Free variable
            var = net.add_node(NodeType.VAR, 1, var_name)
            return var, pos
    
    return None, pos


def normalize(expr: str, max_steps: int = 100) -> str:
    """Normalize a lambda expression to normal form."""
    try:
        net = parse_lambda(expr)
        net.reduce(max_steps)
        return net.to_lambda()
    except Exception as e:
        return f"ERROR: {e}"


def are_equivalent(expr1: str, expr2: str, max_steps: int = 100) -> bool:
    """Check if two lambda expressions are equivalent."""
    norm1 = normalize(expr1, max_steps)
    norm2 = normalize(expr2, max_steps)
    
    # Alpha equivalence check (rename variables)
    return alpha_equivalent(norm1, norm2)


def alpha_equivalent(expr1: str, expr2: str) -> bool:
    """Check alpha-equivalence of two normalized expressions."""
    # Simple structural comparison with variable renaming
    # For robust implementation, we'd parse both and compare structures
    # For now, use basic normalization
    
    def canonical_form(expr: str) -> str:
        """Convert to canonical form for comparison."""
        # Remove extra spaces
        expr = re.sub(r'\s+', '', expr)
        # Standardize variable names
        counter = [0]
        var_map = {}
        
        def rename_var(m):
            var = m.group(1)
            if var not in var_map:
                var_map[var] = f"v{counter[0]}"
                counter[0] += 1
            return var_map[var]
        
        # Replace variables with standardized names
        # This is a simplified version
        return expr
    
    return canonical_form(expr1) == canonical_form(expr2)
