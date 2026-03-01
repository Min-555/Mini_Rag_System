from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class SymbolDoc:
    qualified_name: str  # 例如: "functools.lru_cache"
    kind: str           # function, class, method 等
    signature: str      # 函数签名
    doc: str            # 说明文字
    code_blocks: List[str] = field(default_factory=list)
    url: str = ""       # 拼好的官方文档 URL
    breadcrumb: str = "" # 面包屑路径

@dataclass
class Chunk:
    content: str
    metadata: dict      # 存放 url, title, section_name 等