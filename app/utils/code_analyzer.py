import ast


class CodeAnalyzer:

    @staticmethod
    def analyze_code(source_code: str) -> dict:

        try:
            tree = ast.parse(source_code)

        except SyntaxError as error:
            return {
                "syntax_valid": False,
                "error": error.msg,
                "line": error.lineno
            }

        functions = []
        classes = []
        issues = []

        for node in ast.walk(tree):

            if isinstance(node, ast.ClassDef):
                classes.append(node.name)

            if isinstance(
                node,
                (ast.FunctionDef, ast.AsyncFunctionDef)
            ):

                function_length = (
                    node.end_lineno - node.lineno + 1
                )

                parameters = (
                    node.args.posonlyargs
                    + node.args.args
                    + node.args.kwonlyargs
                )

                parameter_count = len(parameters)

                if parameters and parameters[0].arg in ("self", "cls"):
                    parameter_count -= 1

                if node.args.vararg:
                    parameter_count += 1

                if node.args.kwarg:
                    parameter_count += 1

                has_docstring = bool(ast.get_docstring(node))

                branch_count = CodeAnalyzer.count_branches(node)

                functions.append({
                    "name": node.name,
                    "line": node.lineno,
                    "length": function_length,
                    "parameters": parameter_count,
                    "has_docstring": has_docstring,
                    "branch_count": branch_count
                })

                if not has_docstring:
                    issues.append({
                        "function": node.name,
                        "line": node.lineno,
                        "issue": "Missing docstring",
                        "severity": "Low",
                        "recommendation": "Add a descriptive docstring."
                    })

                if function_length > 50:
                    issues.append({
                        "function": node.name,
                        "line": node.lineno,
                        "issue": "Long function",
                        "severity": "Medium",
                        "recommendation": "Consider splitting into smaller functions."
                    })

                if parameter_count > 5:
                    issues.append({
                        "function": node.name,
                        "line": node.lineno,
                        "issue": "Too many parameters",
                        "severity": "Medium",
                        "recommendation": "Consider grouping related parameters."
                    })

                if branch_count > 10:
                    issues.append({
                        "function": node.name,
                        "line": node.lineno,
                        "issue": "High branching complexity",
                        "severity": "High",
                        "recommendation": "Simplify branching logic."
                    })

        return {
            "syntax_valid": True,
            "total_lines": len(source_code.splitlines()),
            "total_functions": len(functions),
            "total_classes": len(classes),
            "total_issues": len(issues),
            "classes": classes,
            "functions": functions,
            "issues": issues
        }

    @staticmethod
    def count_branches(function_node):

        count = 0
        stack = list(function_node.body)

        while stack:

            node = stack.pop()

            if isinstance(node, (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef,
                ast.Lambda
            )):
                continue

            if isinstance(node, (
                ast.If,
                ast.IfExp,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler
            )):
                count += 1

            if isinstance(node, ast.BoolOp):
                count += len(node.values) - 1

            if isinstance(node, ast.Match):
                count += len(node.cases)

            stack.extend(ast.iter_child_nodes(node))

        return count
