from enum import Enum
from pydantic import BaseModel, Field


class Severity(str, Enum):
    critical = "critical"
    warning = "warning"
    suggestion = "suggestion"


class Issue(BaseModel):
    line: int = Field(description="1-based line number, 0 if the issue is general")
    severity: Severity
    category: str = Field(description="bug, security, performance, or style")
    title: str
    explanation: str
    suggested_fix: str


class ReviewResult(BaseModel):
    summary: str
    score: int = Field(description="Overall quality score from 0 to 100")
    issues: list[Issue]


class ReviewRequest(BaseModel):
    code: str = Field(min_length=1, max_length=10000)
    language: str = "python"

class LinterFinding(BaseModel):
    tool: str
    line: int
    severity: str
    rule: str
    message: str


class ReviewResponse(ReviewResult):
    linter_findings: list[LinterFinding]