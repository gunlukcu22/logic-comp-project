from ast_nodes import ASTNode, Literal, Not, And, Or, Implies, Iff


def eliminate_implications(node: ASTNode) -> ASTNode:
    if isinstance(node, Literal):
        return node
    
    elif isinstance(node, Not):
        return Not(eliminate_implications(node.operand))
    
    elif isinstance(node, And):
        return And(*[eliminate_implications(op) for op in node.operands])
    
    elif isinstance(node, Or):
        return Or(*[eliminate_implications(op) for op in node.operands])
    
    elif isinstance(node, Implies):
        left = eliminate_implications(node.left)
        right = eliminate_implications(node.right)
        return Or(Not(left), right)
    
    elif isinstance(node, Iff):
        left = eliminate_implications(node.left)
        right = eliminate_implications(node.right)
        return And(
            Or(Not(left), right),
            Or(Not(right), left)
        )
    
    else:
        raise ValueError(f"Unknown node type: {type(node)}")


def to_nnf(node: ASTNode) -> ASTNode:
    if isinstance(node, Literal):
        return node
    
    elif isinstance(node, Not):
        operand = node.operand
        
        if isinstance(operand, Not):
            return to_nnf(operand.operand)
        
        if isinstance(operand, Literal):
            return Literal(operand.name, negated=not operand.negated)
        
        if isinstance(operand, And):
            negated_operands = [to_nnf(Not(op)) for op in operand.operands]
            return to_nnf(Or(*negated_operands))
        
        if isinstance(operand, Or):
            negated_operands = [to_nnf(Not(op)) for op in operand.operands]
            return to_nnf(And(*negated_operands))
        
        return Not(to_nnf(operand))
    
    elif isinstance(node, And):
        return And(*[to_nnf(op) for op in node.operands])
    
    elif isinstance(node, Or):
        return Or(*[to_nnf(op) for op in node.operands])
    
    else:
        raise ValueError(f"Unexpected node type in NNF conversion: {type(node)}")


def distribute_or_over_and(node: ASTNode) -> ASTNode:
    if isinstance(node, Literal):
        return node
    
    elif isinstance(node, Not):
        return node
    
    elif isinstance(node, And):
        distributed_operands = [distribute_or_over_and(op) for op in node.operands]
        return And(*distributed_operands)
    
    elif isinstance(node, Or):
        distributed_operands = [distribute_or_over_and(op) for op in node.operands]
        
        and_indices = [i for i, op in enumerate(distributed_operands) if isinstance(op, And)]
        
        if and_indices:
            and_idx = and_indices[0]
            and_node = distributed_operands[and_idx]
            other_operands = [op for i, op in enumerate(distributed_operands) if i != and_idx]
            
            new_and_operands = []
            for and_operand in and_node.operands:
                new_or_operands = other_operands + [and_operand]
                new_or = Or(*new_or_operands)
                new_and_operands.append(distribute_or_over_and(new_or))
            
            return And(*new_and_operands)
        else:
            return Or(*distributed_operands)
    
    else:
        raise ValueError(f"Unexpected node type in distribution: {type(node)}")


def to_cnf(node: ASTNode) -> ASTNode:
    step1 = eliminate_implications(node)
    step2 = to_nnf(step1)
    step3 = distribute_or_over_and(step2)
    return step3


def extract_literals_from_clause(node: ASTNode) -> list:
    if isinstance(node, Literal):
        return [node]
    
    elif isinstance(node, Not):
        if isinstance(node.operand, Literal):
            return [Literal(node.operand.name, negated=True)]
        else:
            return [node]
    
    elif isinstance(node, Or):
        literals = []
        for operand in node.operands:
            literals.extend(extract_literals_from_clause(operand))
        return literals
    
    else:
        return [node]


def flatten_cnf(node: ASTNode) -> list:
    if isinstance(node, And):
        clauses = []
        for operand in node.operands:
            clauses.extend(flatten_cnf(operand))
        return clauses
    
    elif isinstance(node, Or):
        literals = extract_literals_from_clause(node)
        return [literals]
    
    elif isinstance(node, Literal):
        return [[node]]
    
    elif isinstance(node, Not) and isinstance(node.operand, Literal):
        return [[Literal(node.operand.name, negated=True)]]
    
    else:
        return [extract_literals_from_clause(node)]
