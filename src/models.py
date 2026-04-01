from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class ArticleTopic(BaseModel):
    topic: str = Field(..., description="The topic to research and write about")
    target_audience: str = Field(default="general", description="Target audience for the article")
    article_length: str = Field(default="medium", description="Desired length: short, medium, long")
    focus_keywords: Optional[list[str]] = Field(default=None, description="Optional SEO keywords to target")


class ResearchOutput(BaseModel):
    topic: str
    key_findings: list[str]
    sources: list[str]
    statistics: list[str]
    raw_research: str


class ArticleDraft(BaseModel):
    title: str
    outline: list[str]
    content: str
    word_count: int
    target_audience: str


class EditedArticle(BaseModel):
    title: str
    content: str
    improvements_made: list[str]
    readability_score: str
    word_count: int


class SEOAnalysis(BaseModel):
    primary_keyword: str
    secondary_keywords: list[str]
    seo_score: int
    title_optimized: str
    meta_description: str
    keyword_density: dict[str, float]
    recommendations: list[str]
    final_content: str


class FinalArticle(BaseModel):
    title: str
    meta_description: str
    content: str
    word_count: int
    primary_keyword: str
    secondary_keywords: list[str]
    seo_score: int
    key_findings: list[str]
    improvements_made: list[str]
    sources: list[str]
