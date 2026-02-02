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
from ibex.cpp_codegen import CPPBackend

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
    target = getattr(args, 'target', 'native')
    if target == "cpp":
        backend = CPPBackend(ir_program)
        ext = "cpp"
    else:
        backend = CBackend(ir_program)
        ext = "c"

    c_code = backend.generate()

    c_file = f"temp_ibex.{ext}"
    with open(c_file, "w") as f:
        f.write(c_code)

    # 6. Native Compilation (if target is native or cpp)
    target = getattr(args, 'target', 'native')
    if target in ["native", "cpp"] or args.command == "run":
        output_name = getattr(args, 'output', './temp_ibex_bin')

        runtime_dir = os.path.join(os.path.dirname(__file__), "runtime")
        if not os.path.exists(runtime_dir):
            runtime_dir = "src/runtime"

        # For polyglot linking, g++ is safer as it handles stdlib
        compiler = "g++"

        # Collect runtime files
        runtime_files = [os.path.join(runtime_dir, f) for f in os.listdir(runtime_dir) if f.endswith(".c") or f.endswith(".cpp")]
        runtime_files_str = " ".join(runtime_files)

        # Include paths and libraries
        python_flags = subprocess.getoutput("python3-config --includes --libs --embed").replace("\n", " ")
        jni_inc = "-I/usr/lib/jvm/java-21-openjdk-amd64/include -I/usr/lib/jvm/java-21-openjdk-amd64/include/linux"
        jvm_lib = "-L/usr/lib/jvm/java-21-openjdk-amd64/lib/server -ljvm -Wl,-rpath,/usr/lib/jvm/java-21-openjdk-amd64/lib/server"

        cmd = f"{compiler} -O3 -fPIC -I. -Isrc {jni_inc} {c_file} {runtime_files_str} -o {output_name} {python_flags} {jvm_lib} -lpthread -ldl"

        try:
            subprocess.run(cmd, shell=True, check=True)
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
