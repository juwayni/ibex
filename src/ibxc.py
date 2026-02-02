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

    compile_and_build(args)

def compile_and_build(args):
    file_path = args.file
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        sys.exit(1)

    with open(file_path, "r") as f:
        source = f.read()

    diag = DiagnosticsEngine(file_path, source)

    lexer = Lexer(source, diag, file_path)
    tokens = lexer.scan_tokens()
    if diag.has_errors(): sys.exit(1)

    parser = Parser(tokens, diag)
    ast = parser.parse()
    if diag.has_errors(): sys.exit(1)

    analyzer = SemanticAnalyzer(diag)
    analyzer.analyze(ast)
    if diag.has_errors(): sys.exit(1)

    ir_gen = IRGenerator()
    ir_program = ir_gen.generate(ast)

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

    if target in ["native", "cpp"] or args.command == "run":
        output_name = getattr(args, 'output', './temp_ibex_bin')

        runtime_dir = os.path.join(os.path.dirname(__file__), "runtime")
        if not os.path.exists(runtime_dir):
            runtime_dir = "src/runtime"

        compiler = "g++"
        runtime_files = [os.path.join(runtime_dir, f) for f in os.listdir(runtime_dir) if f.endswith(".c") or f.endswith(".cpp")]
        runtime_files_str = " ".join(runtime_files)

        # Build flags
        python_flags = subprocess.getoutput("python3-config --includes --libs --embed").replace("\n", " ")
        jni_inc = "-I/usr/lib/jvm/java-21-openjdk-amd64/include -I/usr/lib/jvm/java-21-openjdk-amd64/include/linux"
        jvm_lib = "-L/usr/lib/jvm/java-21-openjdk-amd64/lib/server -ljvm -Wl,-rpath,/usr/lib/jvm/java-21-openjdk-amd64/lib/server"

        # Adaptive Lua flags
        lua_flags = subprocess.getoutput("pkg-config --cflags --libs lua5.4 2>/dev/null || pkg-config --cflags --libs lua 2>/dev/null || echo ''")

        cmd = f"{compiler} -O3 -fPIC -I. -Isrc {jni_inc} {c_file} {runtime_files_str} -o {output_name} {python_flags} {jvm_lib} {lua_flags} -lpthread -ldl"

        try:
            subprocess.run(cmd, shell=True, check=True)
            if args.command == "run":
                subprocess.run([output_name])
                if os.path.exists(output_name): os.remove(output_name)
        except subprocess.CalledProcessError as e:
            print(f"Native compilation failed: {e}")
            sys.exit(1)
        finally:
             if os.path.exists(c_file): os.remove(c_file)

if __name__ == "__main__":
    main()
