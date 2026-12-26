from pydantic import BaseModel,Field
from datetime import datetime


class RepositoryCreate(BaseModel):
    name : str = Field(
        min_length=1,
        max_length=100
    )
    path: str = Field(
        min_length=1
    )
    
class RepositoryResponse(BaseModel):
    id:int
    name:str
    path:str
    current_branch:str | None
    latest_commit:str | None
    created_at: datetime
    model_config = {
        "from_attributes": True
    }

class RepositoryAnalysisResponse(BaseModel):
    repository_id:int
    
    total_files: int
    total_python_files:int
    
    total_directories:int
    total_classes:int
    total_functions:int
    
    python_files: list[str]

class FunctionInfo(BaseModel):
    name:str
    line_number: int
    end_line_number: int | None
    arguments: list[str]
    is_async: bool
    
class ClassInfo(BaseModel):
    name:str
    line_number: int
    end_line_number: int | None
    methods: list[str]
    
class PythonFileAnalysis(BaseModel):
    file_path:str
    functions: list[FunctionInfo]
    classes: list[ClassInfo]
    imports: list[str]
    analysis_error: str | None = None
    