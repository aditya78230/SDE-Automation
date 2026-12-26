from sqlalchemy import (Column,Integer,String,DateTime,ForeignKey)
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime,timezone

Base = declarative_base()

class Repository(Base):
    
    __tablename__ = "repositories"
    
    id = Column(Integer,primary_key=True,index=True)
    name = Column(String(100),nullable=False)
    path = Column(String(500),nullable=False)
    current_branch = Column(String(100),nullable=True)
    latest_commit = Column(String(100), nullable= True)
    
    created_at = Column(
        DateTime(timezone=True),
        default = lambda: datetime.now(timezone.utc)
    )
    
    analyses = relationship(
        "AnalysisResult",
        back_populates="repository"
    )
    
class AnalysisResult(Base):
    __tablename__ = "analysis_results"
    
    id = Column(Integer,primary_key=True,index=True)
    
    repository_id = Column(
        Integer,
        ForeignKey("repositories.id"),
        nullable = False
    )
    
    total_files = Column(Integer, default = 0)
    total_python_files = Column(Integer,default = 0)
    total_directories = Column(Integer,default=0)
    total_classes = Column(Integer,default = 0)
    total_functions = Column(Integer,default=0)
    
    analysed_at = Column(
        DateTime(timezone=True),
        default= lambda:datetime.now(timezone.utc)
        
    )
    
    repository = relationship(
        "Repository",
        back_populates="analyses"    
    )