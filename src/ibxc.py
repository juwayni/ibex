import sys
import argparse
import os
import subprocess
from ibex.lexer import Lexer
from ibex.parser import Parser
from ibex.diagnostics import DiagnosticsEngine
from ibex.semantics import SemanticAnalyzer
from ibex.ir_gen import IRGenerator
from ibex.codegen import CBackend

def main():
    parser = argparse.ArgumentParser(description="Ibex Compiler (ibxc)")
    subparsers = parser.add_subparsers(dest="command")

    build_parser = subparsers.add_parser("build", help="Build an Ibex project")
    build_parser.add_argument("file", help="Input .ibx file")
    build_parser.add_argument("-o", "--output", help="Output binary name", default="out")
    build_parser.add_argument("--target", help="Compilation target", default="native")

    run_parser = subparsers.add_parser("run", help="Run an Ibex program")
    run_parser.add_argument("file", help="Input .ibx file")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    if args.command in ["build", "run"]:
        compile_and_build(args)

def compile_and_build(args):
    file_path = args.file
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        sys.exit(1)

    with open(file_path, "r") as f:
        source = f.read()

    diag = DiagnosticsEngine(file_path, source)

    # 1. Lexing
    lexer = Lexer(source, diag, file_path)
    tokens = lexer.scan_tokens()
    if diag.has_errors(): sys.exit(1)

    # 2. Parsing
    parser = Parser(tokens, diag)
    ast = parser.parse()
    if diag.has_errors(): sys.exit(1)

    # 3. Semantic Analysis
    analyzer = SemanticAnalyzer(diag)
    analyzer.analyze(ast)
    if diag.has_errors(): sys.exit(1)

    # 4. IR Generation
    ir_gen = IRGenerator()
    ir_program = ir_gen.generate(ast)

    # 5. Codegen
    backend = CBackend(ir_program)
    c_code = backend.generate()

    c_file = "temp_ibex.c"
    with open(c_file, "w") as f:
        f.write(c_code)

    # 6. Native Compilation (if target is native)
    target = getattr(args, 'target', 'native')
    if target == "native" or args.command == "run":
        output_name = getattr(args, 'output', './temp_ibex_bin')

        # Link against runtime
        # Assume runtime.c is in src/runtime/ relative to this script or bundled
        runtime_c = os.path.join(os.path.dirname(__file__), "runtime", "runtime.c")

        # Check if runtime.c exists where expected (during dev)
        if not os.path.exists(runtime_c):
             # Try other common path
             runtime_c = "src/runtime/runtime.c"

        cmd = ["gcc", "-O3", "-I.", "-Isrc", c_file, runtime_c, "-o", output_name, "-lpthread"]
        # Add Python if needed (based on imports, but here always for simplicity of the driver)
        # cmd += ["$(python3-config --cflags --ldflags)"] # Doesn't work in list, need shell expansion

        try:
            subprocess.run(f"gcc -O3 -I. -Isrc {c_file} {runtime_c} -o {output_name} -lpthread", shell=True, check=True)
            if args.command == "run":
                subprocess.run([output_name])
                os.remove(output_name)
        except subprocess.CalledProcessError as e:
            print(f"Native compilation failed: {e}")
            sys.exit(1)
        finally:
            pass # if os.path.exists(c_file): os.remove(c_file)

if __name__ == "__main__":
    main()
