import sys

class Diagnostic:
    def __init__(self, level, message, line, column, file_path, source=None):
        self.level = level
        self.message = message
        self.line = line
        self.column = column
        self.file_path = file_path
        self.source = source

    def __str__(self):
        prefix = f"{self.file_path}:{self.line}:{self.column}: {self.level}: {self.message}"
        if self.source:
            lines = self.source.splitlines()
            if 0 < self.line <= len(lines):
                error_line = lines[self.line - 1]
                indicator = " " * (self.column - 1) + "^"
                return f"{prefix}\n{error_line}\n{indicator}"
        return prefix

class Diagnostics:
    def __init__(self, file_path="<unknown>", source=""):
        self.file_path = file_path
        self.source = source
        self.errors = []

    def error(self, message, line, column):
        diag = Diagnostic("error", message, line, column, self.file_path, self.source)
        self.errors.append(diag)
        print(diag, file=sys.stderr)

    def fatal(self, message, line, column):
        self.error(message, line, column)
        sys.exit(1)

    def has_errors(self):
        return len(self.errors) > 0

    def dump(self):
        for err in self.errors:
            print(err, file=sys.stderr)
