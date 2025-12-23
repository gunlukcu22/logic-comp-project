from typing import Optional
from ast_nodes import ASTNode, Literal, Not, And, Or, Implies, Iff


class Parser:
    def __init__(self, formula: str):
        self.formula = formula.strip()
        self.pos = 0
        self.length = len(self.formula)
    
    def parse(self) -> ASTNode:
        if not self.formula:
            raise ValueError("Empty formula")
        
        result = self.parse_iff()
        
        self.skip_whitespace()
        if self.pos < self.length:
            raise ValueError(f"Unexpected character at position {self.pos}: '{self.formula[self.pos]}'")
        
        return result
    
    def skip_whitespace(self):
        while self.pos < self.length and self.formula[self.pos].isspace():
            self.pos += 1
    
    def current_char(self) -> Optional[str]:
        if self.pos >= self.length:
            return None
        return self.formula[self.pos]
    
    def peek(self, offset: int = 0) -> Optional[str]:
        pos = self.pos + offset
        if pos >= self.length:
            return None
        return self.formula[pos]
    
    def consume(self, expected: str = None) -> str:
        if self.pos >= self.length:
            if expected:
                raise ValueError(f"Expected '{expected}' but reached end of formula")
            return None
        
        char = self.formula[self.pos]
        if expected and char != expected:
            raise ValueError(f"Expected '{expected}' but found '{char}' at position {self.pos}")
        
        self.pos += 1
        return char
    
    def parse_iff(self) -> ASTNode:
        left = self.parse_implies()
        
        self.skip_whitespace()
        if self.pos < self.length and self.formula[self.pos:self.pos+3] == "<->":
            self.pos += 3
            self.skip_whitespace()
            right = self.parse_iff()
            return Iff(left, right)
        
        return left
    
    def parse_implies(self) -> ASTNode:
        left = self.parse_and_or()
        
        self.skip_whitespace()
        if self.pos < self.length and self.formula[self.pos:self.pos+2] == "->":
            self.pos += 2
            self.skip_whitespace()
            right = self.parse_implies()
            return Implies(left, right)
        
        return left
    
    def parse_and_or(self) -> ASTNode:
        left = self.parse_not()
        
        while True:
            self.skip_whitespace()
            
            if self.pos < self.length and self.formula[self.pos] == "^":
                self.pos += 1
                self.skip_whitespace()
                right = self.parse_not()
                left = And(left, right)
                continue
            
            if self.pos < self.length and self.formula[self.pos] == "v":
                self.pos += 1
                self.skip_whitespace()
                right = self.parse_not()
                left = Or(left, right)
                continue
            
            if self.pos + 2 < self.length and self.formula[self.pos:self.pos+3].upper() == "AND":
                if (self.pos == 0 or not self.formula[self.pos-1].isalnum()) and \
                   (self.pos + 3 >= self.length or not self.formula[self.pos+3].isalnum()):
                    self.pos += 3
                    self.skip_whitespace()
                    right = self.parse_not()
                    left = And(left, right)
                    continue
            
            if self.pos + 1 < self.length and self.formula[self.pos:self.pos+2].upper() == "OR":
                if (self.pos == 0 or not self.formula[self.pos-1].isalnum()) and \
                   (self.pos + 2 >= self.length or not self.formula[self.pos+2].isalnum()):
                    self.pos += 2
                    self.skip_whitespace()
                    right = self.parse_not()
                    left = Or(left, right)
                    continue
            
            break
        
        return left
    
    def parse_not(self) -> ASTNode:
        self.skip_whitespace()
        
        if self.pos < self.length and self.formula[self.pos] == "~":
            self.pos += 1
            self.skip_whitespace()
            operand = self.parse_not()
            return Not(operand)
        
        if self.pos + 2 < self.length and self.formula[self.pos:self.pos+3].upper() == "NOT":
            if (self.pos == 0 or not self.formula[self.pos-1].isalnum()) and \
               (self.pos + 3 >= self.length or not self.formula[self.pos+3].isalnum()):
                self.pos += 3
                self.skip_whitespace()
                operand = self.parse_not()
                return Not(operand)
        
        return self.parse_atom()
    
    def parse_atom(self) -> ASTNode:
        self.skip_whitespace()
        
        if self.pos >= self.length:
            raise ValueError("Unexpected end of formula")
        
        char = self.formula[self.pos]
        
        if char == "(":
            self.pos += 1
            self.skip_whitespace()
            result = self.parse_iff()
            self.skip_whitespace()
            
            if self.pos >= self.length or self.formula[self.pos] != ")":
                raise ValueError("Unmatched opening parenthesis")
            
            self.pos += 1
            return result
        
        if char.isalnum():
            var_name = self.parse_variable()
            return Literal(var_name)
        
        raise ValueError(f"Unexpected character '{char}' at position {self.pos}")
    
    def parse_variable(self) -> str:
        start = self.pos
        
        while self.pos < self.length and self.formula[self.pos].isalnum():
            self.pos += 1
        
        if self.pos == start:
            raise ValueError("Expected variable name")
        
        return self.formula[start:self.pos]


def parse_formula(formula: str) -> ASTNode:
    parser = Parser(formula)
    return parser.parse()
