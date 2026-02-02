from .ast import *
from .ir import *

class IRGenerator:
    def __init__(self):
        self.program = IRProgram()
        self.current_func = None
        self.reg_count = 0
        self.label_count = 0
        self.aliases = {}
        self.loop_stack = [] # (start, end) labels

    def next_reg(self):
        self.reg_count += 1
        return f"v{self.reg_count}"

    def next_label(self, prefix="L"):
        self.label_count += 1
        return f"{prefix}{self.label_count}"

    def generate(self, ast_program):
        for stmt in ast_program.statements:
            if isinstance(stmt, useStmt):
                name = stmt.alias or stmt.path.split(".")[-1]
                self.aliases[name] = stmt.path
            self.visit(stmt)
        return self.program

    def emit(self, op, result=None, args=None):
        instr = IRInstruction(op, result, args)
        self.current_func.add(instr)
        return result

    def visit(self, node):
        if node is None: return
        if isinstance(node, funDecl):
            func = IRFunction(node.name, node.params)
            self.current_func = func
            self.program.add_function(func)
            for stmt in node.body:
                self.visit(stmt)
            if not self.current_func.blocks[self.current_func.current_block] or self.current_func.blocks[self.current_func.current_block][-1].op != IROp.RET:
                self.emit(IROp.RET, args=[None])
            self.current_func = None

        elif isinstance(node, letStmt):
            val = self.evaluate(node.initializer)
            self.emit(IROp.STORE, args=[node.name, val])

        elif isinstance(node, ifStmt):
            cond = self.evaluate(node.condition)
            then_label = self.next_label("then")
            else_label = self.next_label("else")
            merge_label = self.next_label("merge")

            self.emit(IROp.BR, args=[cond, then_label, else_label])

            self.current_func.set_block(then_label)
            for stmt in node.then_branch:
                self.visit(stmt)
            if not self.current_func.blocks[self.current_func.current_block] or self.current_func.blocks[self.current_func.current_block][-1].op != IROp.RET:
                 self.emit(IROp.JMP, args=[merge_label])

            self.current_func.set_block(else_label)
            if node.else_branch:
                for stmt in node.else_branch:
                    self.visit(stmt)
            if not self.current_func.blocks[self.current_func.current_block] or self.current_func.blocks[self.current_func.current_block][-1].op != IROp.RET:
                 self.emit(IROp.JMP, args=[merge_label])

            self.current_func.set_block(merge_label)

        elif isinstance(node, loopStmt):
            start_label = self.next_label("loop_start")
            body_label = self.next_label("loop_body")
            end_label = self.next_label("loop_end")

            self.loop_stack.append((start_label, end_label))

            self.emit(IROp.JMP, args=[start_label])
            self.current_func.set_block(start_label)
            self.emit(IROp.JMP, args=[body_label])

            self.current_func.set_block(body_label)
            for stmt in node.body:
                self.visit(stmt)
            self.emit(IROp.JMP, args=[start_label])

            self.current_func.set_block(end_label)
            self.loop_stack.pop()

        elif isinstance(node, returnStmt):
            val = self.evaluate(node.value) if node.value else None
            self.emit(IROp.RET, args=[val])

        elif isinstance(node, matchExpr):
            val = self.evaluate(node.expr)
            merge_label = self.next_label("match_merge")

            for pattern, body in node.arms:
                arm_label = self.next_label("arm")
                skip_label = self.next_label("skip")
                p_val = self.evaluate(pattern)
                cond = self.next_reg()
                self.emit(IROp.EQ, result=cond, args=[val, p_val])
                self.emit(IROp.BR, args=[cond, arm_label, skip_label])

                self.current_func.set_block(arm_label)
                self.visit(body)
                self.emit(IROp.JMP, args=[merge_label])

                self.current_func.set_block(skip_label)

            self.emit(IROp.JMP, args=[merge_label])
            self.current_func.set_block(merge_label)

        elif isinstance(node, (Expression, list)):
            if isinstance(node, list):
                for s in node: self.visit(s)
            else:
                self.evaluate(node)

    def evaluate(self, node):
        if node is None: return None
        if isinstance(node, literal):
            reg = self.next_reg()
            return self.emit(IROp.CONST, result=reg, args=[node.value])

        elif isinstance(node, identifier):
            if node.name in self.aliases:
                 reg = self.next_reg()
                 return self.emit(IROp.CONST, result=reg, args=[self.aliases[node.name]])
            reg = self.next_reg()
            return self.emit(IROp.LOAD, result=reg, args=[node.name])

        elif isinstance(node, binaryExpr):
            if node.operator.type.name == "DOT":
                 left = self.evaluate(node.left)
                 reg = self.next_reg()
                 return self.emit(IROp.LOAD, result=reg, args=[f"{left}.{node.right.name}"])

            left = self.evaluate(node.left)
            right = self.evaluate(node.right)
            reg = self.next_reg()
            op_map = {"+": IROp.ADD, "-": IROp.SUB, "*": IROp.MUL, "/": IROp.DIV, "==": IROp.EQ}
            op = op_map.get(node.operator.value, IROp.ADD)

            if node.operator.value == "+":
                 return self.emit(IROp.CALL, result=reg, args=["ibex_string_concat", left, right])
            else:
                 return self.emit(op, result=reg, args=[left, right])

        elif isinstance(node, callExpr):
            if isinstance(node.callee, identifier) and node.callee.name == "print":
                args = [self.evaluate(a) for a in node.args]
                reg = self.next_reg()
                return self.emit(IROp.CALL, result=reg, args=["ibex_print_str"] + args)

            if isinstance(node.callee, identifier) and node.callee.name in self.aliases:
                path = self.aliases[node.callee.name]
                parts = path.split(".")
                reg = self.next_reg()
                args = [self.evaluate(a) for a in node.args]
                if parts[0] == "jvm":
                     return self.emit(IROp.FFICALL, result=reg, args=["jvm", ".".join(parts[1:]), "init"] + args)
                return self.emit(IROp.FFICALL, result=reg, args=[parts[0], ".".join(parts[1:])] + args)

            if isinstance(node.callee, binaryExpr) and node.callee.operator.type.name == "DOT":
                if isinstance(node.callee.left, identifier):
                    reg = self.next_reg()
                    args = [self.evaluate(a) for a in node.args]
                    return self.emit(IROp.FFICALL, result=reg, args=[node.callee.left.name, node.callee.right.name] + args)

            callee_val = self.evaluate(node.callee)
            args = [self.evaluate(a) for a in node.args]
            reg = self.next_reg()
            return self.emit(IROp.CALL, result=reg, args=[callee_val] + args)

        return self.next_reg()
