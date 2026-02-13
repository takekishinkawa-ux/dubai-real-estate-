"""
PDF/テキスト解析モジュール
ファクトシートやブロシュアからテキストを抽出する。
"""

import io
from typing import Optional

import pdfplumber


def extract_text_from_pdf(pdf_file) -> str:
    """PDFファイルからテキストを抽出する"""
    text_parts = []
    with pdfplumber.open(pdf_file) as pdf:
        for i, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(f"--- Page {i + 1} ---\n{page_text}")

            # テーブルがあれば抽出
            tables = page.extract_tables()
            for table in tables:
                if table:
                    table_text = _format_table(table)
                    if table_text:
                        text_parts.append(f"[Table on Page {i + 1}]\n{table_text}")

    return "\n\n".join(text_parts)


def _format_table(table: list) -> str:
    """テーブルデータをテキスト形式に変換"""
    rows = []
    for row in table:
        if row:
            cleaned = [str(cell).strip() if cell else "" for cell in row]
            rows.append(" | ".join(cleaned))
    return "\n".join(rows)


def extract_text_from_bytes(file_bytes: bytes, filename: str) -> Optional[str]:
    """バイトデータからテキストを抽出（PDF対応）"""
    if filename.lower().endswith(".pdf"):
        return extract_text_from_pdf(io.BytesIO(file_bytes))
    # テキストファイルの場合
    try:
        return file_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return file_bytes.decode("latin-1", errors="replace")
