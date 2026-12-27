from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.models import Repository
from app.schemas.repository import (
    RepositoryCreate,
    RepositoryResponse,
    RepositoryAnalysisResponse
)
from app.services.repository_service import (
    register_repository,
    analyse_repository
)

router = APIRouter(
    prefix = "/api/repository",
    tags=["Repositories"]
)


@router.post("",response_model=RepositoryResponse,status_code=201)
def create_repository(
    request:RepositoryCreate,
    db:Session = Depends(get_db)
):
    try:
        repository = register_repository(
            db = db,
            name = request.name,
            path = request.path
        )
        return repository
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
    
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("",response_model = list[RepositoryResponse])
def get_repositories(
    db:Session = Depends(get_db)
):
    repositories = (
        db.query(Repository).all()
        
    )
    return repositories

@router.get(
    "/{repository_id}",
    response_model=RepositoryResponse
)
def get_repository(
    repository_id:int,
    db:Session = Depends(get_db)
):
    repository = (
        db.query(Repository)
        .filter(
            Repository.id == repository_id
        )
        .first()
    )
    if not repository:
        raise HTTPException(
            status_code=404,
            detail = "Repository not found"
        )
    return repository

@router.post(
    "{repository_id}/analyse",
    response_model=RepositoryAnalysisResponse
)
def analyse_repository_endpoint(
  repository_id:int,
  db: Session = Depends(get_db)  
):
    repository = (
        db.query(Repository)
        .filter(
            Repository.id == repository_id
        )
        .first()
    )
    if not repository:
        raise HTTPException(
            status_code = 404,
            detail = "Repository not found"
        )
    
    try:
        result = analyse_repository(
            db=db,
            repository=repository
        )
        structure = result["structure"]
        analysis = result["analysis"]
        return {
            "repository_id" : repository.id,
            "analysis_id": analysis.id,
            "total_files":structure["total_files"],
            "total_python_files": structure["total_python_files"],

            "total_directories": structure["total_directories"],

            "total_classes": analysis.total_classes,

            "total_functions": analysis.total_functions,

            "python_files": structure["python_files"],

            "file_analyses": result["file_analyses"],

            "scan_errors": structure["scan_errors"]
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Repository analysis failed: {error}"
        )