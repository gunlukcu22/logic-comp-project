import sys
from parser import parse_formula
from transformer import to_cnf, flatten_cnf
from dimacs import encode_to_dimacs


def test_case(name: str, formula: str, expected_cnf_pattern: str = None):
    print(f"\n{'='*70}")
    print(f"Test Case: {name}")
    print(f"{'='*70}")
    print(f"Formula: {formula}")
    print()
    
    try:
        ast = parse_formula(formula)
        print(f"[OK] Parsed successfully")
        print(f"  AST: {ast}")
        print()
        
        cnf = to_cnf(ast)
        print(f"[OK] Transformed to CNF")
        print(f"  CNF: {cnf}")
        print()
        
        clauses = flatten_cnf(cnf)
        print(f"[OK] Extracted {len(clauses)} clause(s):")
        for i, clause in enumerate(clauses, 1):
            clause_str = " v ".join(str(lit) for lit in clause)
            print(f"  Clause {i}: {clause_str}")
        print()
        
        dimacs = encode_to_dimacs(cnf, original_formula=formula)
        print(f"[OK] DIMACS encoding:")
        print("-" * 70)
        print(dimacs)
        print("-" * 70)
        
        return True
    
    except Exception as e:
        print(f"[FAIL] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("=" * 70)
    print("Propositional Logic to CNF Converter - Test Suite")
    print("=" * 70)
    
    results = []
    
    results.append(test_case(
        "Test 1: Simple Implication",
        "A -> B",
        "~A v B"
    ))
    
    results.append(test_case(
        "Test 2: Biconditional with Implication (Deep Nesting)",
        "(A <-> B) -> C"
    ))
    
    results.append(test_case(
        "Test 3: Complex Formula with All Operators",
        "~A ^ (B v C) -> (D <-> E)"
    ))
    
    results.append(test_case(
        "Test 4: Deeply Nested Formula",
        "((A -> B) -> (C -> D)) -> ((E <-> F) -> G)"
    ))
    
    results.append(test_case(
        "Test 5: Multiple Implications and Biconditionals",
        "(A -> B) ^ (B -> C) ^ (C <-> D) ^ (D <-> E)"
    ))
    
    print("\n" + "=" * 70)
    print("Test Summary")
    print("=" * 70)
    passed = sum(results)
    total = len(results)
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("[OK] All tests passed!")
        return 0
    else:
        print(f"[FAIL] {total - passed} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
