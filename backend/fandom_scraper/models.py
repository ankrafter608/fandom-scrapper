from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from datetime import datetime

class WikiFile(BaseModel):
    url: str
    name: str
    mime: Optional[str] = None

class WikiPage(BaseModel):
    title: str
    url: str
    pageid: int
    content_text: str
    content_markdown: Optional[str] = None
    infobox: Dict[str, str] = Field(default_factory=dict)
    categories: List[str] = Field(default_factory=list)
    images: List[str] = Field(default_factory=list)
    last_modified: Optional[datetime] = None

class WikiConfig(BaseModel):
    wiki_name: str
    base_url: str = Field(description="Format: https://{wiki_name}.fandom.com/api.php")
