from .ast import *
from .ir import *

class IRGenerator:
    def __init__(self):
        self.program = IRProgram()
        self.current_func = None
        self.reg_count = 0
        self.label_count = 0

    def next_reg(self):
        self.reg_count += 1
        return f"r{self.reg_count}"

    def next_label(self, prefix="L"):
        self.label_count += 1
        return f"{prefix}{self.label_count}"

    def generate(self, ast_program):
        for stmt in ast_program.statements:
            self.visit(stmt)
        return self.program

    def visit(self, node):
        if node is None: return
        if isinstance(node, funDecl):
            func = IRFunction(node.name, node.params)
            self.current_func = func
            self.program.add_function(func)
            for stmt in node.body:
                self.visit(stmt)
            if not any(isinstance(i, IRReturn) for i in func.instructions):
                func.add(IRReturn(None))
            self.current_func = None

        elif isinstance(node, letStmt):
            val = self.evaluate(node.initializer)
            self.current_func.add(IRStore(node.name, val))

        elif isinstance(node, ifStmt):
            cond = self.evaluate(node.condition)
            then_label = self.next_label("then")
            else_label = self.next_label("else")
            merge_label = self.next_label("merge")

            self.current_func.add(IRBranch(cond, then_label, else_label))

            self.current_func.add(IRLabel(then_label))
            for stmt in node.then_branch:
                self.visit(stmt)
            self.current_func.add(IRJump(merge_label))

            self.current_func.add(IRLabel(else_label))
            if node.else_branch:
                for stmt in node.else_branch:
                    self.visit(stmt)
            self.current_func.add(IRJump(merge_label))

            self.current_func.add(IRLabel(merge_label))

        elif isinstance(node, loopStmt):
            start_label = self.next_label("loop_start")
            end_label = self.next_label("loop_end")

            self.current_func.add(IRLabel(start_label))
            if node.iterator:
                # Range loop simplified
                iter_reg = self.next_reg()
                self.current_func.add(IRConstant(0, iter_reg))
                self.current_func.add(IRStore(node.iterator, iter_reg))

            for stmt in node.body:
                self.visit(stmt)

            self.current_func.add(IRJump(start_label))
            self.current_func.add(IRLabel(end_label))

        elif isinstance(node, returnStmt):
            val = self.evaluate(node.value) if node.value else None
            self.current_func.add(IRReturn(val))

        elif isinstance(node, (Expression, list)):
            if isinstance(node, list):
                for s in node: self.visit(s)
            else:
                self.evaluate(node)

    def evaluate(self, node):
        if node is None: return None
        if isinstance(node, literal):
            reg = self.next_reg()
            self.current_func.add(IRConstant(node.value, reg))
            return reg

        elif isinstance(node, identifier):
            reg = self.next_reg()
            self.current_func.add(IRLoad(node.name, reg))
            return reg

        elif isinstance(node, binaryExpr):
            left = self.evaluate(node.left)
            right = self.evaluate(node.right)
            reg = self.next_reg()
            if node.operator.value == "+":
                 if isinstance(node.left, literal) and isinstance(node.left.value, str):
                     self.current_func.add(IRCall("ibex_str_concat", [left, right], reg))
                     return reg
            self.current_func.add(IRBinary(node.operator.value, left, right, reg))
            return reg

        elif isinstance(node, callExpr):
            if isinstance(node.callee, binaryExpr) and node.callee.operator.type.name == "DOT":
                if isinstance(node.callee.left, identifier):
                    reg = self.next_reg()
                    args = [self.evaluate(a) for a in node.args]
                    self.current_func.add(IRFFICall("any", node.callee.left.name, node.callee.right.name, args, reg))
                    return reg

            callee_val = self.evaluate(node.callee)
            args = [self.evaluate(a) for a in node.args]
            reg = self.next_reg()
            self.current_func.add(IRCall(callee_val, args, reg))
            return reg

        elif isinstance(node, (doExpr, handleExpr)):
            # Effects are complex for IR, just return dummy for now
            reg = self.next_reg()
            self.current_func.add(IRConstant(0, reg))
            return reg

        elif isinstance(node, listLiteral):
            reg = self.next_reg()
            self.current_func.add(IRConstant("[]", reg))
            return reg

        elif isinstance(node, mapLiteral):
            reg = self.next_reg()
            self.current_func.add(IRConstant("{}", reg))
            return reg

        return self.next_reg() # Fallback
