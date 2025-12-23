from abc import ABC, abstractmethod
from typing import List, Optional


class ASTNode(ABC):
    @abstractmethod
    def __str__(self) -> str:
        pass
    
    @abstractmethod
    def __eq__(self, other) -> bool:
        pass


class Literal(ASTNode):
    def __init__(self, name: str, negated: bool = False):
        self.name = name
        self.negated = negated
    
    def __str__(self) -> str:
        return f"~{self.name}" if self.negated else self.name
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Literal):
            return False
        return self.name == other.name and self.negated == other.negated
    
    def __hash__(self) -> int:
        return hash((self.name, self.negated))


class Not(ASTNode):
    def __init__(self, operand: ASTNode):
        self.operand = operand
    
    def __str__(self) -> str:
        return f"~({self.operand})"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Not):
            return False
        return self.operand == other.operand


class And(ASTNode):
    def __init__(self, *operands: ASTNode):
        self.operands = list(operands)
    
    def __str__(self) -> str:
        return "(" + " ^ ".join(str(op) for op in self.operands) + ")"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, And):
            return False
        if len(self.operands) != len(other.operands):
            return False
        return all(a == b for a, b in zip(self.operands, other.operands))


class Or(ASTNode):
    def __init__(self, *operands: ASTNode):
        self.operands = list(operands)
    
    def __str__(self) -> str:
        return "(" + " v ".join(str(op) for op in self.operands) + ")"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Or):
            return False
        if len(self.operands) != len(other.operands):
            return False
        return all(a == b for a, b in zip(self.operands, other.operands))


class Implies(ASTNode):
    def __init__(self, left: ASTNode, right: ASTNode):
        self.left = left
        self.right = right
    
    def __str__(self) -> str:
        return f"({self.left} -> {self.right})"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Implies):
            return False
        return self.left == other.left and self.right == other.right


class Iff(ASTNode):
    def __init__(self, left: ASTNode, right: ASTNode):
        self.left = left
        self.right = right
    
    def __str__(self) -> str:
        return f"({self.left} <-> {self.right})"
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, Iff):
            return False
        return self.left == other.left and self.right == other.right
