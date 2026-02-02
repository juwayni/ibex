from .ast import *
from .lexer import TokenType

class CBackend:
    def __init__(self, ast):
        self.ast = ast
        self.output = []
        self.indent_level = 0

    def emit(self, text):
        self.output.append("    " * self.indent_level + text)

    def generate(self):
        self.output.append('#include "ibex/runtime.h"')
        self.output.append("")

        for stmt in self.ast.statements:
            self.visit(stmt)

        return "\n".join(self.output)

    def visit(self, node):
        if isinstance(node, FnDecl):
            ret_type = self.map_type(node.return_type, "void")
            params = ", ".join([f"{self.map_type(p[1], 'int')} {p[0]}" for p in node.params])
            self.emit(f"{ret_type} {node.name}({params}) {{")
            self.indent_level += 1
            for stmt in node.body:
                self.visit(stmt)
            self.indent_level -= 1
            self.emit("}")
            self.output.append("")

        elif isinstance(node, LetStmt):
            type_str = self.map_type(node.type_expr, "int")
            init = self.evaluate(node.initializer)
            self.emit(f"{type_str} {node.name} = {init};")

        elif isinstance(node, IfStmt):
            cond = self.evaluate(node.condition)
            self.emit(f"if ({cond}) {{")
            self.indent_level += 1
            for stmt in node.then_branch:
                self.visit(stmt)
            self.indent_level -= 1
            if node.else_branch:
                self.emit("} else {")
                self.indent_level += 1
                for stmt in node.else_branch:
                    self.visit(stmt)
                self.indent_level -= 1
            self.emit("}")

        elif isinstance(node, WhileStmt):
            cond = self.evaluate(node.condition)
            self.emit(f"while ({cond}) {{")
            self.indent_level += 1
            for stmt in node.body:
                self.visit(stmt)
            self.indent_level -= 1
            self.emit("}")

        elif isinstance(node, ForStmt):
            # C lowering for for-in list (simplified)
            iter_name = node.iterator
            iterable = self.evaluate(node.iterable)
            self.emit(f"// Simplified for loop over {iterable}")
            self.emit(f"for (int i_idx = 0; i_idx < 10; i_idx++) {{ // Dummy range")
            self.indent_level += 1
            self.emit(f"int {iter_name} = i_idx; // Simplified element access")
            for stmt in node.body:
                self.visit(stmt)
            self.indent_level -= 1
            self.emit("}")

        elif isinstance(node, HandleStmt):
            self.emit("// Effect Handle Block")
            for op, params, h_body in node.handlers:
                handler_func_name = f"handler_{op}_{id(node)}"
                self.output.insert(3, f"void* {handler_func_name}(void* arg) {{")
                # Simplified: map arg to params
                # self.output.insert(4, f"    // handler body for {op}")
                self.output.insert(4, "    return NULL;")
                self.output.insert(5, "}")
                self.emit(f"ibex_push_handler(\"{op}\", {handler_func_name});")

            for stmt in node.body:
                self.visit(stmt)

            for _ in node.handlers:
                self.emit("ibex_pop_handler();")

        elif isinstance(node, ReturnStmt):
            val = self.evaluate(node.value) if node.value else ""
            self.emit(f"return {val};")

        elif isinstance(node, ImportStmt):
            if node.is_foreign:
                self.emit(f"// Foreign import: {node.path} as {node.alias}")
            else:
                self.emit(f"// Native import: {node.path}")

        elif isinstance(node, Expression):
            self.emit(f"{self.evaluate(node)};")

    def evaluate(self, node):
        if isinstance(node, Literal):
            if isinstance(node.value, str):
                return f'"{node.value}"'
            if node.value is True: return "true"
            if node.value is False: return "false"
            if node.value is None: return "NULL"
            return str(node.value)

        elif isinstance(node, Identifier):
            return node.name

        elif isinstance(node, BinaryExpr):
            left = self.evaluate(node.left)
            right = self.evaluate(node.right)
            if node.operator.type == TokenType.DOT:
                return f"{left}.{right}"
            if node.operator.type == TokenType.PLUS:
                # Basic check for string concat (prototype logic)
                if '"' in left or '"' in right:
                    return f"ibex_str_concat({left}, {right})"
            return f"({left} {node.operator.value} {right})"

        elif isinstance(node, CallExpr):
            callee = self.evaluate(node.callee)
            if callee == "print":
                callee = "ibex_print_str" # Simplified for prototype

            if isinstance(node.args, dict):
                # Struct init
                return f"/* struct init for {callee} */ {{0}}"

            args = ", ".join([self.evaluate(a) for a in node.args])
            return f"{callee}({args})"

        elif isinstance(node, ListLiteral):
            elements = ", ".join([self.evaluate(e) for e in node.elements])
            return f"{{ {elements} }}"

        elif isinstance(node, PerformExpr):
            args = ", ".join([self.evaluate(a) for a in node.args])
            return f"ibex_perform(\"{node.effect_op}\", (void*)(size_t){args})"

        elif isinstance(node, MatchExpr):
            # Very simplified C lowering for match
            return "/* match expression (not fully implemented in C backend) */"

        return "/* Unknown Expr */"

    def map_type(self, ibex_type, default="void"):
        if ibex_type == "int": return "int"
        if ibex_type == "float": return "double"
        if ibex_type == "string": return "const char*"
        if ibex_type == "bool": return "bool"
        if ibex_type is None: return default
        return ibex_type
