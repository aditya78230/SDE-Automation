import ast
import os
import hashlib

from pathlib import Path
from collections import defaultdict
from functools import lru_cache

from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from app.core.confit import (
    CHROMA_PERSTIST_DIRECTORY,
    EMBEDDING_MODEL
)

def calculate_hash(content:str) -> str:
    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()
    
def get_node_start_line(node):
    start_line = node.lineno
    decorators = getattr(node,"decorator_list",[])
    
    if decorators:
        start_line = min(
            start_line,
            min(decorator.lineno for decorator in decorators)
        )
        
    return start_line

def get_source_lines(
    lines: list[str],
    start_line:int,
    end_line:int
) -> str:
    return lines[start_line-1:end_line]

def split_large_chunk(
    content:str,
    start_line:int,
    max_lines:int = 120,
    overlap: int= 15
):
    lines = content.splitlines(keepends=True)
    if len(lines)<=max_lines:
        return [
            {
                "content":content,
                "start_line": start_line,
                "end_line":start_line+len(lines)-1
            }
        ]
        
    chunks = []
    step = max_lines - overlap
    for index in range(0,len(lines),step):
        chunks_lines = lines[index:index+max_lines]
        
        if not chunk_lines:
            continue
        chunk_start = start_line+index
        chunk_end = chunk_start + len(chunks_lines)-1
        
        chunk.append({
            "content": "".join(chunks_lines),
            "start_line": chunk_start,
            "end_line":chunk_end
        })
    return chunks

def chunk_python_file(
    file_path:Path,
    repository_root:Path,
    repository_id:int
) -> list[Document]:
    try:
        content = file_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    
    if not content.strip():
        return []
    
    relative_path = file_path.relative_to(
        repository_root
    ).as_posix()
    
    file_hash = calculate_hash(content)
    lines = content.splitlines(keepends=True)
    documents = []
    try:
        tree = ast.parse(content,filename=relative_path)
    except SyntaxError:
        raw_chunks = split_large_chunk(
            content,
            start_line = 1
        )
        for index,chunk in enumerate(raw_chunks):
            documents.append(
                Document(
                    page_content=chunk["content"],
                    metadata = {
                        "repository_id": str(repository_id),
                        "source_path": relative_path,
                        "symbol_name": "syntax_error_region",
                        "symbol_type": "raw_code",
                        "start_line":chunk["start_line"],
                        "end_line":chunk["end_line"],
                        "language":"python",
                        "file_hash":file_hash,
                        "chunk_index":index
                    }
                )
            )
        return documents
    
    nodes = []
    for node in tree.body:
        if isinstance(
            node,
            (ast.FunctionDef,ast.AsyncFunctionDef)
        ):
            nodes.append({
                "node":node,
                "symbol_name":node.name,
                "symbol_type":"function",
                "class_name":None
            })
        elif isinstance(node,ast.ClassDef):
            methods = [
                child 
                for child in node.body
                if isinstance(
                    child,
                    (ast.FunctionDef,ast.AsyncFunctionDef)
                )
            ]
            if not methods:
                nodes.append({
                    "node":node,
                    "symbol_name":node.name,
                    "symbol_type":"class",
                    "class_name":None
                })
            else:
                first_method_line = min(
                    get_node_start_line(method)
                    for method in methods
                )
                class_start = get_node_start_line(node)
                if first_method_line > class_start:
                    header_end = first_method_line - 1
                    
                    nodes.append({
                        "start_line":class_start,
                        "end_line":header_end,
                        "symbol_name":node.name,
                        "symbol_type":"class_context",
                        "class_name":node.name
                    })
                    for method in methods:
                        nodes.append({
                            "node":method,
                            "symbol_name":method.name,
                            "symbol_type":"method",
                            "class_name":node.name
                        })
    imports = [
        node
        for node in tree.body
        if isinstance(node,(ast.Import,ast.ImportFrom))
    ]
    
    if imports:
        import_start = min(node.lineno for node in imports)
        import_end = max(node.end_lineno for node in imports)
        
        import_content = get_source_lines(
            lines,
            import_start,
            import_end
        )
        
        nodes.append({
            "start_line":import_start,
            "end_line": import_end,
            "symbol_name":"module_imports",
            "symbol_type": None,
            "content": import_content
        })
    
    covered_lines = set()
    
    for item in nodes:
        if "node" in item:
            start = get_node_start_line(item["node"])
            end = item["node"].end_lineno
        else:
            start = item["start_line"]
            end = item["end_line"]
        
        covered_lines.update(range(start,end+1))
    
    module_lines = []
    for node in tree.body:
        if isinstance(
            node,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef,
                ast.Import,
                ast.ImportFrom
            )
        ):
            continue
        
        start = node.lineno
        end = node.end_lineno
        
        if not any(
            line in covered_lines
            for line in range(start,end+1)
        ):
            module_lines.append(node)

    for node in module_lines:
        nodes.append({
            "node":node,
            "symbol_name":"module_level_code",
            "symbol_type":"module",
            "class_name":None
        })
    
    for index,item in enumerate(nodes):
        if "content" in item:
            chunk_content = item["content"]
            start_line = item["start_line"]
            end_line = item["end_line"]
            
        else:
            node = item["node"]
            start_line = get_node_start_line(node)
            end_line = node.end_lineno
            
            chunk_content = get_source_lines(
                lines,
                start_line,
                end_line
            )
        
        if not chunk_content.strip():
            continue
        
        if item["symbol_type"] == "method":
            chunk_content = (
                f"# Class: {item['class_name']}\n"
                + chunk_content
                
            )
        raw_chunks = split_large_chunck(
            chunk_content,
            start_line
        )
        
        for part_index,chunck in enumerate(raw_chunks):
            metadata = {
                "repository_id" : str(repository_id),
                "source_path": relative_path,
                "symbol_name": item["symbol_name"],
                "end_line":chunck["end_line"],
                "language":"python",
                "file_hash":file_hash,
                "chunck_index":index*1000+part_index
            }
            documents.append(
                Document(
                    page_content=chunk["content"],
                    metadata = metadata
                )
            )
    return documents