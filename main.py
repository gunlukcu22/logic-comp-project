import sys
import argparse
from parser import parse_formula
from transformer import to_cnf
from dimacs import encode_to_dimacs


def process_formula(formula: str, output_file: str = None) -> str:
    try:
        print(f"Parsing formula: {formula}", file=sys.stderr)
        ast = parse_formula(formula)
        print(f"AST: {ast}", file=sys.stderr)
        
        print("Transforming to CNF...", file=sys.stderr)
        cnf = to_cnf(ast)
        print(f"CNF: {cnf}", file=sys.stderr)
        
        print("Encoding to DIMACS format...", file=sys.stderr)
        dimacs_output = encode_to_dimacs(cnf, original_formula=formula)
        
        if output_file:
            with open(output_file, 'w') as f:
                f.write(dimacs_output)
            print(f"Output written to {output_file}", file=sys.stderr)
        else:
            print(dimacs_output)
        
        return dimacs_output
    
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Convert propositional logic formulas to DIMACS CNF format",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py "(A -> B) ^ C"
  python main.py -f input.txt -o output.cnf
  python main.py "A <-> B"
  python main.py "~A v (B ^ C)"
        """
    )
    
    parser.add_argument(
        'formula',
        nargs='?',
        help='The logical formula to convert (or use -f for file input)'
    )
    
    parser.add_argument(
        '-f', '--file',
        dest='input_file',
        help='Read formula from a file'
    )
    
    parser.add_argument(
        '-o', '--output',
        dest='output_file',
        help='Write output to a file (default: stdout)'
    )
    
    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='Suppress progress messages (only output DIMACS)'
    )
    
    args = parser.parse_args()
    
    if args.quiet:
        import os
        sys.stderr = open(os.devnull, 'w')
    
    if args.input_file:
        try:
            with open(args.input_file, 'r') as f:
                formula = f.read().strip()
        except FileNotFoundError:
            print(f"Error: File '{args.input_file}' not found", file=sys.stderr)
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.formula:
        formula = args.formula
    else:
        parser.print_help()
        sys.exit(1)
    
    process_formula(formula, args.output_file)


if __name__ == "__main__":
    main()
