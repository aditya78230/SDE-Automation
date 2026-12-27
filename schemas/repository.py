
from datetime import datetime

from pydantic import BaseModel, Field


# -------------------------
# Repository registration
# -------------------------

class RepositoryCreate(BaseModel):

    name: str = Field(
        min_length=1,
        max_length=100
    )

    path: str = Field(
        min_length=1
    )


class RepositoryResponse(BaseModel):

    id: int
    name: str
    path: str

    current_branch: str | None
    latest_commit: str | None

    created_at: datetime

    model_config = {
        "from_attributes": True
    }


# -------------------------
# Function information
# -------------------------

class FunctionInfo(BaseModel):

    name: str

    line_number: int

    end_line_number: int | None

    arguments: list[str]

    is_async: bool


# -------------------------
# Class information
# -------------------------

class ClassInfo(BaseModel):

    name: str

    line_number: int

    end_line_number: int | None

    methods: list[str]


# -------------------------
# Python file analysis
# -------------------------

class PythonFileAnalysis(BaseModel):

    file_path: str

    functions: list[FunctionInfo]

    classes: list[ClassInfo]

    imports: list[str]

    analysis_error: str | None = None


# -------------------------
# Repository analysis
# -------------------------

class RepositoryAnalysisResponse(BaseModel):

    repository_id: int

    analysis_id: int

    total_files: int

    total_python_files: int

    total_directories: int

    total_classes: int

    total_functions: int

    python_files: list[str]

    file_analyses: list[PythonFileAnalysis]

    scan_errors: list[str] = []

class CodeIndexResponse(BaseModel):
    repository_id: int
    total_python_files: int
    indexed_files: int
    changed_files:int
    removed_files:int
    skipped_files:int
    total_chunks:int
    message:str
    
class CodeSearchRequest(BaseModel):
    query:str = Field(
        min_length=3,
        description="Question about the repository code"
    )
    
    top_k:int = Field(
        default = 5,
        ge = 1,
        le = 20
    )
    use_mmr:bool = False
    
class CodeChunkResult(BaseModel):
    content:str
    source_path:str
    symbol_name:str
    start_line:int
    end_line:int
    relevance_score:float | None = None
    
class CodeSearchResponse(BaseModel):
    repository_id:int
    query:str
    total_results:int
    results: list[CodeChunkResult] = Field(
        default_factory=int
    )