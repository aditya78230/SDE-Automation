import ast
from app.schemas.repository import (
    FunctionInfo,
    ClassInfo,
    PythonFileAnalysis
)

def extract_function_info(node):
    arguments = [
        arg.arg
        for arg in node.args.posonlyargs
        + node.args.args
    ]
    
    if node.args.vararg:
        arguments.append(
            "*"+ node.args.vararg.arg
        )
    arguments.extend(
        arg.arg
        for arg in node.args.kwonlyargs
    )
    
    if node.args.kwarg:
        arguments.append(
            '**' + node.args.kwarg.arg
        )
    
    return FunctionInfo(
        name = node.name,
        line_number =  node.lineno,
        end_line_number = node.end_lineno,
        arguments = arguments,
        is_async = isinstance(
            node,
            ast.AsyncFunctionDef
        )
    )
    
def analyse_python_file(file_path:str):
    try:
        with open(
           file_path,
           "r",
           encoding="utf-8"
       ) as file:
            source_code = file.read()
            tree = ast.parse(
                source_code,
                filename = file_path
            )
            functions = []
            classes = []
            imports = []
            
            for node in tree.body:
                if isinstance(
                    node,
                    (
                        ast.FunctionDef,
                        ast.AsyncFunctionDef
                    )
                ):
                    functions.append(
                        extract_function_info(node)
                    )
                    
                elif isinstance(node,ast.ClassDef):
                    methods = []
                    for child in node.body:
                        if isinstance(
                            child,
                            (
                                ast.FunctionDef,
                                ast.AsyncFunctionDef
                            )
                        ):
                            methods.append(child.name)
                    classes.append(
                        ClassInfo(
                            name = node.name,
                            line_number = node.lineno,
                            end_line_number = node.end_lineno,
                            methods = methods
                        )
                    )
                
                elif isinstance(node,ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                
                elif isinstance(node,ast.ImportFrom):
                    module = node.module or ""
                    for alias in node.names:
                        imports.append(
                            f"{module}.{alias.name}"
                        )
        return PythonFileAnalysis(
            file_path = file_path,
            functions= functions,
            classes = classes,
            imports = imports,
            analysis_error= None
        )
    
    except (
        SyntaxError,
        UnicodeDecodeError,
        OSError
    ) as error:
        return PythonFileAnalysis(
            file_path=file_path,
            functions=[],
            classes=[],
            imports=[],
            analysis_error=str(error)
        )
    