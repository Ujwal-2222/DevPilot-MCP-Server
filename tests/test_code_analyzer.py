from app.utils.code_analyzer import CodeAnalyzer


def test_valid_python_code():
    result = CodeAnalyzer.analyze_code("x = 10")
    assert result["syntax_valid"] is True


def test_invalid_python_code():
    result = CodeAnalyzer.analyze_code("def broken(:")
    assert result["syntax_valid"] is False
    assert "error" in result


def test_empty_code():
    result = CodeAnalyzer.analyze_code("")
    assert result["total_lines"] == 0
    assert result["total_functions"] == 0
    assert result["total_issues"] == 0


def test_function_detection():
    code = "def hello():\n    return 1"
    result = CodeAnalyzer.analyze_code(code)
    assert result["total_functions"] == 1


def test_class_detection():
    code = "class Student:\n    pass"
    result = CodeAnalyzer.analyze_code(code)
    assert result["total_classes"] == 1
    assert "Student" in result["classes"]


def test_missing_docstring():
    code = "def hello():\n    return 1"
    result = CodeAnalyzer.analyze_code(code)
    assert any(
        issue["issue"] == "Missing docstring"
        for issue in result["issues"]
    )


def test_documented_function():
    code = 'def hello():\n    """Greeting."""\n    return 1'
    result = CodeAnalyzer.analyze_code(code)
    assert result["total_issues"] == 0


def test_excessive_parameters():
    code = "def add(a,b,c,d,e,f):\n    return a"
    result = CodeAnalyzer.analyze_code(code)
    assert any(
        issue["issue"] == "Too many parameters"
        for issue in result["issues"]
    )


def test_long_function():
    code = "def example():\n" + "    x = 1\n" * 55
    result = CodeAnalyzer.analyze_code(code)
    assert any(
        issue["issue"] == "Long function"
        for issue in result["issues"]
    )


def test_high_branching_complexity():
    code = "def example(x):\n"
    code += "    if x:\n        x -= 1\n" * 12
    result = CodeAnalyzer.analyze_code(code)
    assert any(
        issue["issue"] == "High branching complexity"
        for issue in result["issues"]
    )


def test_async_function():
    code = "async def fetch_data():\n    return 1"
    result = CodeAnalyzer.analyze_code(code)
    assert result["total_functions"] == 1


def test_multiple_functions():
    code = "def first():\n    pass\n\ndef second():\n    pass"
    result = CodeAnalyzer.analyze_code(code)
    assert result["total_functions"] == 2


def test_self_parameter_exclusion():
    code = "class Demo:\n    def run(self, value):\n        return value"
    result = CodeAnalyzer.analyze_code(code)
    assert result["functions"][0]["parameters"] == 1


def test_boolean_branch_count():
    code = "def check(a,b):\n    if a and b:\n        return True"
    result = CodeAnalyzer.analyze_code(code)
    assert result["functions"][0]["branch_count"] == 2


def test_nested_function_complexity():
    code = """
def outer():
    def inner(x):
        if x:
            return True
    return inner
"""
    result = CodeAnalyzer.analyze_code(code)
    assert result["total_functions"] == 2
    assert result["functions"][0]["branch_count"] == 0
