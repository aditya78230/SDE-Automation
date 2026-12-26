from pathlib import Path
from git import Repo
from git.exc import (
    InvalidGitRepositoryError,
    NoSuchPathError,
    GitCommandError
)

def get_repository_metadata(repo_path:str):
    path = Path(repo_path).expanduser().resolve()
    
    if not path.exists():
        raise FileNotFoundError(
            "Repository path does not exist"
        )
        
    if not path.is_dir():
        raise ValueError(
            "Provided path is not a directory"
        )
        
    try:
        repo = Repo(
            path,
            search_parent_directories=False
        )
        
        if repo.head.is_detached:
            current_branch = None
            
        else:
            current_branch = repo.active_branch.name
        
        latest_commit = (
            repo.head.commit.hexsha
            if repo.head.is_valid()
            else None
        )
        
        return {
            "path": str(path),
            "current_branch": current_branch,
            "latest_commit":latest_commit
        }
    except InvalidGitRepositoryError:
        raise ValueError(
            "Directoryis not a valid Git repository"
        )
    
    except NoSuchPathError:
        raise FileNotFoundError(
            "Repository path does not exist"
        )
    
    except GitCommandError as error:
        raise ValueError(
            f"Unable to read Git repository: {error}"
        )
    