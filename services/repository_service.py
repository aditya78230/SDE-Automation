from pathlib import Path
from sqlalchemy.orm import Session
from app.database.models import AnalysisResult, Repository
from app.git.repository_manager import (
    get_repository_metadata
)
import os
from app.parser.python_parser import (
    analyse_python_file
)

IGNORED_DIRECTORIES = {
    ".git",
    "__pycache__",
    "venv",
    ".venv",
    "node_modules",
    ".idea",
    ".pytest_cache"
}

def register_repository(
    db:Session,
    name:str,
    path:str
):
    metadata = get_repository_metadata(path)
    normalized_path = metadata["path"]
    existing = (
        db.query(Repository)
        .filter(
            Repository.path == normalized_path
        )
        .first()
    )
    if existing:
        raise ValueError(
            "Repository is already registered"
        )
    repository = Repository(
        name=name,
        path=normalized_path,
        current_branch=metadata["current_branch"],
        latest_commit=metadata["latest_commit"]
    )
    
    db.add(repository)
    db.commit()
    db.refresh(repository)
    
    return repository

def explore_repository(repo_path: str):
    root = Path(repo_path).resolve()
    
    if not root.exists() or not root.is_dir():
        raise ValueError(
            "Invalid repository directory"
        )
    
    files = []
    directories = []
    python_files = []
    scan_errors=[]
    
    def handle_error(error):
        scan_errors.append(str(error))
        
    for current_root, dir_names, file_names in os.walk(
        root,
        topdown = True,
        followlinks=False,
        onerror = handle_error
        
    ):
        current_path = Path(current_root)
        dir_names[:] = [
            name
            for name in dir_names
            if name not in IGNORED_DIRECTORIES
            and not (current_path/name).is_symlink()
        ]
        
        for directory in dir_names:
            full_path = current_path/directory
            relative_path = full_path.relative_to(root)
            directories.append(
                relative_path.as_posix()
            )
        for filename in file_names:
            full_path = current_path/filename
            if full_path.is_symlink():
                continue
            
            if not full_path.is_file():
                continue
            
            relative_path = full_path.relative_to(root)
            relative_path = relative_path.as_posix()
            files.append(relative_path)
            if full_path.suffix.lower() == ".py":
                python_files.append(relative_path)
                
    return {
        "files": files,
        "directories": directories,
        "python_files": python_files,

        "total_files": len(files),
        "total_directories": len(directories),
        "total_python_files": len(python_files),

        "scan_errors": scan_errors
    }
    
def analyse_repository(db,repository):
    structure = explore_repository(
        repository.path
    )
    file_analyses = []
    total_classes = 0
    total_functions = 0
    
    for relative_path in structure["python_files"]:
        full_path = (
            Path(repository.path)/relative_path
        )
        result = analyse_python_file(
            str(full_path)
        )
        file_analyses.append(result)
        
        total_classes += len(result.classes)
        total_functions += len(result.functions)
        total_functions += sum(len(class_info.methods) for class_info in result.classes)
        
    analysis = AnalysisResult(
        repository_id = repository.id,
        total_files = structure["total_files"],
        total_python_files = structure["total_python_files"],
        total_directories = structure["total_directories"],
        total_classes = total_classes,
        total_functions = total_functions
    )
    
    try:
        db.add(analysis)
        db.commit()
        db.refresh(analysis)
        
    except Exception:
        db.rollback()
        raise 

    return {
        "structure": structure,
        "analysis": analysis,
        "file_analyses":file_analyses
    }