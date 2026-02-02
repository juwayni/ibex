import sys
import argparse
from ibex.lexer import Lexer
from ibex.parser import Parser
from ibex.semantics import SemanticAnalyzer
from ibex.ir_gen import IRGenerator
from ibex.codegen import CBackend

def main():
    parser = argparse.ArgumentParser(description="Ibex Compiler")
    parser.add_argument("source", help="Ibex source file")
    parser.add_argument("-o", "--output", help="Output C file", default="out.c")
    args = parser.parse_args()

    try:
        with open(args.source, "r") as f:
            source = f.read()

        lexer = Lexer(source)
        tokens = lexer.scan_tokens()

        parser_ibx = Parser(tokens)
        ast = parser_ibx.parse()

        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)

        ir_gen = IRGenerator()
        ir_program = ir_gen.generate(ast)

        backend = CBackend(ir_program)
        c_code = backend.generate()

        with open(args.output, "w") as f:
            f.write(c_code)

        print(f"Successfully compiled {args.source} to {args.output}")

    except Exception as e:
        print(f"Compilation error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
