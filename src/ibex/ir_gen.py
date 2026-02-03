from .ast import *
from .ir import *

class IRGen:
    def __init__(self):
        self.program = IRProgram()
        self.current_func = None
        self.reg_count = 0
        self.label_count = 0
        self.aliases = {}
        self.loop_stack = []
        self.namespace = []
        self.locals = set()

    def next_reg(self):
        self.reg_count += 1
        return f"v{self.reg_count}"

    def next_label(self, prefix="L"):
        self.label_count += 1
        return f"{prefix}{self.label_count}"

    def get_full_name(self, name):
        if not self.namespace: return name
        return ".".join(self.namespace + [name])

    def generate(self, ast_program):
        self.visit(ast_program.statements)
        return self.program

    def emit(self, op, result=None, args=None):
        if not self.current_func: return None
        instr = IRInstruction(op, result, args)
        self.current_func.add(instr)
        return result

    def visit(self, node, is_last=False):
        if node is None: return
        if isinstance(node, list):
            for i, stmt in enumerate(node):
                self.visit(stmt, is_last=(is_last and i == len(node)-1))
        elif isinstance(node, modDecl):
            self.namespace.append(node.name)
            self.visit(node.body)
            self.namespace.pop()
        elif isinstance(node, funDecl):
            full_name = self.get_full_name(node.name)
            func = IRFunction(full_name, node.params)
            self.current_func = func
            self.locals = set([p[0] for p in node.params])
            self.program.add_function(func)
            self.visit(node.body, is_last=True)
            if not self.current_func.blocks[self.current_func.current_block] or self.current_func.blocks[self.current_func.current_block][-1].op != IROp.RET:
                self.emit(IROp.RET, args=[None])
            self.current_func = None
            self.locals = set()
        elif isinstance(node, (letStmt, ifStmt, loopStmt, returnStmt, breakStmt, continueStmt, useStmt, modDecl, typeDecl, effectDecl)):
             # These are statements that don't directly return values
             if isinstance(node, letStmt):
                val = self.evaluate(node.initializer)
                full_name = self.get_full_name(node.name)
                if self.current_func:
                     self.locals.add(full_name)
                     self.emit(IROp.STORE, args=[full_name, val])
                else: self.emit(IROp.STORE, args=[full_name, val])
             elif isinstance(node, ifStmt):
                cond = self.evaluate(node.condition)
                then_l, else_l, merge_l = self.next_label("then"), self.next_label("else"), self.next_label("merge")
                self.emit(IROp.BR, args=[cond, then_l, else_l])
                self.current_func.set_block(then_l)
                self.visit(node.then_branch, is_last=is_last)
                if not self.current_func.blocks[self.current_func.current_block] or self.current_func.blocks[self.current_func.current_block][-1].op != IROp.RET:
                     self.emit(IROp.JMP, args=[merge_l])
                self.current_func.set_block(else_l)
                if node.else_branch: self.visit(node.else_branch, is_last=is_last)
                if not self.current_func.blocks[self.current_func.current_block] or self.current_func.blocks[self.current_func.current_block][-1].op != IROp.RET:
                     self.emit(IROp.JMP, args=[merge_l])
                self.current_func.set_block(merge_l)
             elif isinstance(node, loopStmt):
                start_l, body_l, end_l = self.next_label("loop_start"), self.next_label("loop_body"), self.next_label("loop_end")
                self.loop_stack.append((start_l, end_l))
                self.emit(IROp.JMP, args=[start_l])
                self.current_func.set_block(start_l)
                self.emit(IROp.JMP, args=[body_l])
                self.current_func.set_block(body_l)
                self.visit(node.body)
                self.emit(IROp.JMP, args=[start_l])
                self.current_func.set_block(end_l)
                self.loop_stack.pop()
             elif isinstance(node, returnStmt):
                val = self.evaluate(node.value) if node.value else None
                self.emit(IROp.RET, args=[val])
             elif isinstance(node, useStmt):
                name = node.alias or node.path.split(".")[-1]
                self.aliases[name] = node.path
             elif isinstance(node, breakStmt):
                if self.loop_stack: self.emit(IROp.JMP, args=[self.loop_stack[-1][1]])
             elif isinstance(node, continueStmt):
                if self.loop_stack: self.emit(IROp.JMP, args=[self.loop_stack[-1][0]])
        elif isinstance(node, Expression):
            val = self.evaluate(node)
            if is_last: self.emit(IROp.RET, args=[val])

    def evaluate(self, node):
        if node is None: return None
        if isinstance(node, list):
             last_res = None
             for stmt in node: last_res = self.evaluate(stmt)
             return last_res

        if node.__class__.__name__ == 'literal':
            reg = self.next_reg()
            return self.emit(IROp.CONST, result=reg, args=[node.value])
        elif node.__class__.__name__ == 'identifier':
            if node.name in self.aliases: return node.name
            full_name = node.name if node.name in self.locals else self.get_full_name(node.name)
            reg = self.next_reg()
            return self.emit(IROp.LOAD, result=reg, args=[full_name])
        elif node.__class__.__name__ == 'binaryExpr':
            if node.operator.type.name == "EQ":
                 right = self.evaluate(node.right)
                 if node.left.__class__.__name__ == 'identifier':
                      full_name = node.left.name if node.left.name in self.locals else self.get_full_name(node.left.name)
                      self.emit(IROp.STORE, args=[full_name, right])
                      return right
                 return right
            if node.operator.type.name == "DOT":
                 if node.left.__class__.__name__ == 'identifier':
                      if node.left.name in self.aliases:
                           path = self.aliases[node.left.name]
                           reg = self.next_reg()
                           if path.split(".")[0] in ["python", "jvm", "cpp", "csharp", "lua", "dart", "r"]:
                                return f"{path}.{node.right.name}"
                           else: return self.emit(IROp.LOAD, result=reg, args=[f"{path}.{node.right.name}"])
                      reg = self.next_reg()
                      return self.emit(IROp.LOAD, result=reg, args=[f"{node.left.name}.{node.right.name}"])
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
            return self.emit(op, result=reg, args=[left, right])
        elif node.__class__.__name__ == 'callExpr':
            reg = self.next_reg()
            if node.callee.__class__.__name__ == 'identifier':
                if node.callee.name == "print":
                    args = [self.evaluate(a) for a in node.args]
                    return self.emit(IROp.CALL, result=reg, args=["ibex_print_str"] + args)
                if node.callee.name == "resume":
                    val = self.evaluate(node.args[0]) if node.args else None
                    return self.emit(IROp.RET, args=[val])
                if node.callee.name in self.aliases:
                    path = self.aliases[node.callee.name]
                    parts = path.split(".")
                    args = [self.evaluate(a) for a in node.args]
                    if parts[0] in ["python", "jvm", "cpp", "csharp", "lua", "dart", "r"]:
                        return self.emit(IROp.FFICALL, result=reg, args=[parts[0], ".".join(parts[1:]), "init"] + args)
                    else: return self.emit(IROp.CALL, result=reg, args=[path] + args)
            if node.callee.__class__.__name__ == 'binaryExpr' and node.callee.operator.type.name == "DOT":
                 if node.callee.left.__class__.__name__ == 'identifier' and node.callee.left.name in self.aliases:
                      path = self.aliases[node.callee.left.name]
                      parts = path.split(".")
                      args = [self.evaluate(a) for a in node.args]
                      if parts[0] in ["python", "jvm", "cpp", "csharp", "lua", "dart", "r"]:
                           return self.emit(IROp.FFICALL, result=reg, args=[parts[0], ".".join(parts[1:] + [node.callee.right.name])] + args)
                      else: return self.emit(IROp.CALL, result=reg, args=[".".join(parts + [node.callee.right.name])] + args)
            callee_val = self.evaluate(node.callee)
            args = [self.evaluate(a) for a in node.args]
            return self.emit(IROp.CALL, result=reg, args=[callee_val] + args)
        elif node.__class__.__name__ == 'doExpr':
            reg = self.next_reg()
            body = node.body if isinstance(node.body, list) else [node.body]
            if body and body[0].__class__.__name__ == 'callExpr':
                 op_name = body[0].callee.name if body[0].callee.__class__.__name__ == 'identifier' else "unknown"
                 args = [self.evaluate(a) for a in body[0].args]
                 perform_args = [f'"{op_name}"']
                 if args: perform_args.append(args[0])
                 else: perform_args.append(None)
                 return self.emit(IROp.CALL, result=reg, args=["ibex_perform"] + perform_args)
            return reg
        elif node.__class__.__name__ == 'handleExpr':
            reg = self.next_reg()
            for op_name, arg_names, handler_body in node.handlers:
                 handler_func_name = self.next_label(f"handler_{op_name}")
                 old_func, old_locals = self.current_func, self.locals
                 func = IRFunction(handler_func_name, [("arg", "any", False)])
                 self.current_func, self.locals = func, set(["arg"])
                 if arg_names:
                      self.emit(IROp.STORE, args=[arg_names[0], "arg"])
                      self.locals.add(arg_names[0])
                 self.program.add_function(func)
                 res = self.evaluate(handler_body)
                 self.emit(IROp.RET, args=[res])
                 self.current_func, self.locals = old_func, old_locals
                 self.emit(IROp.CALL, args=["ibex_push_handler", f'"{op_name}"', handler_func_name])
            body_res = self.evaluate(node.body)
            for _ in node.handlers: self.emit(IROp.CALL, args=["ibex_pop_handler"])
            return body_res
        elif node.__class__.__name__ == 'matchExpr':
            val = self.evaluate(node.expr)
            merge_l, result_reg = self.next_label("match_merge"), self.next_reg()
            for pattern, body in node.arms:
                arm_l, skip_l = self.next_label("arm"), self.next_label("skip")
                if pattern.__class__.__name__ == 'identifier' and pattern.name == "_":
                    self.current_func.set_block(arm_l)
                    arm_val = self.evaluate(body)
                    self.emit(IROp.STORE, args=[result_reg, arm_val])
                    self.emit(IROp.JMP, args=[merge_l])
                    break
                p_val = self.evaluate(pattern)
                cond = self.next_reg()
                self.emit(IROp.EQ, result=cond, args=[val, p_val])
                self.emit(IROp.BR, args=[cond, arm_l, skip_l])
                self.current_func.set_block(arm_l)
                arm_val = self.evaluate(body)
                self.emit(IROp.STORE, args=[result_reg, arm_val])
                self.emit(IROp.JMP, args=[merge_l])
                self.current_func.set_block(skip_l)
            self.emit(IROp.JMP, args=[merge_l])
            self.current_func.set_block(merge_l)
            return result_reg
        elif isinstance(node, (letStmt, funDecl, ifStmt, loopStmt, returnStmt, breakStmt, continueStmt, useStmt, modDecl, typeDecl, effectDecl)):
             self.visit(node)
             return None
        return self.next_reg()
