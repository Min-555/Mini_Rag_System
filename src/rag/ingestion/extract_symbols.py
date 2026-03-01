import logging
from bs4 import BeautifulSoup
from src.rag.ingestion.models import SymbolDoc
from src.rag.ingestion.selectors import SYMBOL_TAGS, MAIN_CONTAINER

logger = logging.getLogger("rag-stdlib.ingestion.extract_symbols")

def extract_symbols_from_soup(soup: BeautifulSoup, page_url: str) -> list[SymbolDoc]:
    symbols = []
    # 只在主内容区寻找
    container = soup.select_one(MAIN_CONTAINER) or soup
    
    # 找到所有的 API 定义块
    dl_blocks = container.select(SYMBOL_TAGS)
    
    for dl in dl_blocks:
        dt = dl.find("dt", recursive=False)
        dd = dl.find("dd", recursive=False)
        
        if not dt or not dd:
            continue
            
        # 1. 提取标识符 (如 os.path.join)
        qualified_name = dt.get("id", "unknown")
        
        # 2. 提取签名 (去重空格和特殊符号)
        signature = dt.get_text(" ", strip=True).replace("\xb6", "") # 移除 ¶ 符号
        
        # 3. 提取文档内容
        # 剔除内部嵌套的 dl (防止重复提取子方法)
        doc_text = dd.get_text("\n", strip=True)
        
        # 4. 提取代码块
        code_blocks = [pre.get_text() for pre in dd.select("div.highlight pre")]
        
        symbol = SymbolDoc(
            qualified_name=qualified_name,
            kind=dl.get("class", [""])[1] if len(dl.get("class", [])) > 1 else "unknown",
            signature=signature,
            doc=doc_text,
            code_blocks=code_blocks,
            url=f"{page_url}#{qualified_name}"
        )
        symbols.append(symbol)
        
    return symbols