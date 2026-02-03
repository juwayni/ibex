#!/usr/bin/env python3
import sys
import os
import argparse
import subprocess

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from ibex.project import Project
from ibex.codegen_c import CBackend

def get_jni_flags():
    java_home = os.environ.get("JAVA_HOME")
    if not java_home:
        try:
            java_path = subprocess.check_output("readlink -f $(which java)", shell=True).decode().strip()
            java_home = java_path.split("/bin/")[0]
        except:
            # Common paths
            for p in ["/usr/lib/jvm/java-21-openjdk-amd64", "/usr/lib/jvm/default-java"]:
                if os.path.exists(p):
                    java_home = p; break

    if java_home:
        inc = f"-I{java_home}/include -I{java_home}/include/linux -I{java_home}/include/darwin"
        lib = f"-L{java_home}/lib/server -ljvm -Wl,-rpath,{java_home}/lib/server"
        return f"{inc} {lib}"
    return ""

def dump_ast(node, indent=0):
    pref = "  " * indent
    if node is None:
        print(f"{pref}None")
    elif isinstance(node, list):
        for item in node: dump_ast(item, indent)
    elif hasattr(node, '__dict__'):
        print(f"{pref}{node.__class__.__name__}")
        for k, v in node.__dict__.items():
            print(f"{pref}  {k}:")
            if isinstance(v, (list, object)) and not isinstance(v, (str, int, float, bool)) and v is not None:
                dump_ast(v, indent + 2)
            else:
                print(f"{pref}    {v}")
    else:
        print(f"{pref}{node}")

def main():
    parser = argparse.ArgumentParser(description="Ibex Compiler (ibxc)")
    parser.add_argument("source", help="Ibex source file or project directory")
    parser.add_argument("-o", "--output", help="Output binary name", default="out")
    parser.add_argument("--c-only", action="store_true", help="Only generate C code")
    parser.add_argument("--dump-ast", action="store_true", help="Dump AST for debugging")
    args = parser.parse_args()

    if os.path.isdir(args.source):
        project_root = args.source
        main_file = os.path.join(project_root, "main.ibx")
    else:
        project_root = os.path.dirname(os.path.abspath(args.source))
        main_file = args.source

    if not os.path.exists(main_file):
        print(f"Error: Could not find main file {main_file}")
        sys.exit(1)

    project = Project(project_root)
    if args.dump_ast:
        project.load_file(main_file)
        for name, prog in project.programs.items():
            print(f"AST for {name}:")
            dump_ast(prog)

    ir_module = project.compile(main_file)
    if not ir_module:
        sys.exit(1)

    backend = CBackend(ir_module)
    c_code = backend.generate()

    c_file = f"{args.output}.c"
    with open(c_file, "w") as f:
        f.write(c_code)

    if args.c_only:
        print(f"Generated {c_file}")
        return

    # Compile to native
    print(f"Compiling {args.output}...")

    runtime_dir = os.path.join(os.path.dirname(__file__), "src", "runtime")
    runtime_sources = [os.path.join(runtime_dir, f) for f in os.listdir(runtime_dir) if f.endswith(".c") or f.endswith(".cpp")]

    python_flags = subprocess.getoutput("python3-config --includes --libs --embed").replace("\n", " ")
    jni_flags = get_jni_flags()

    cmd = [
        "g++", "-O3", "-fPIC", "-I.", "-Isrc",
        c_file
    ] + runtime_sources + [
        "-o", args.output
    ] + python_flags.split() + jni_flags.split() + ["-lpthread", "-ldl"]

    try:
        subprocess.run(cmd, check=True)
        print(f"Successfully built {args.output}")
        if os.path.exists(c_file): os.remove(c_file)
    except subprocess.CalledProcessError as e:
        print(f"Compilation failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
