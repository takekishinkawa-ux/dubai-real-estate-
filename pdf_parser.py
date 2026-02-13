"""
ファイル解析モジュール
ファクトシートやブロシュアからテキストを抽出する。
PDF / 画像(JPG, PNG, WEBP) / Word(DOCX) / テキスト に対応。
"""

import io
import base64
from typing import Optional

import pdfplumber
from PIL import Image


# 対応ファイル拡張子
SUPPORTED_EXTENSIONS = {
    "pdf": "PDF",
    "jpg": "画像",
    "jpeg": "画像",
    "png": "画像",
    "webp": "画像",
    "docx": "Word",
    "txt": "テキスト",
    "csv": "CSV",
}

IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}


def get_file_extension(filename: str) -> str:
    """ファイル名から拡張子を取得"""
    return filename.rsplit(".", 1)[-1].lower() if "." in filename else ""


def is_image_file(filename: str) -> bool:
    """画像ファイルかどうか判定"""
    return get_file_extension(filename) in IMAGE_EXTENSIONS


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


def extract_text_from_docx(file_bytes: bytes) -> str:
    """DOCXファイルからテキストを抽出する（python-docx不要の簡易版）"""
    import zipfile
    import xml.etree.ElementTree as ET

    text_parts = []
    with zipfile.ZipFile(io.BytesIO(file_bytes)) as zf:
        if "word/document.xml" in zf.namelist():
            with zf.open("word/document.xml") as f:
                tree = ET.parse(f)
                root = tree.getroot()
                ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
                for para in root.iter(f"{{{ns['w']}}}p"):
                    texts = []
                    for run in para.iter(f"{{{ns['w']}}}t"):
                        if run.text:
                            texts.append(run.text)
                    if texts:
                        text_parts.append("".join(texts))
    return "\n".join(text_parts)


def image_to_base64(file_bytes: bytes, filename: str) -> dict:
    """画像ファイルをbase64エンコードしてClaude Vision用のdictを返す"""
    ext = get_file_extension(filename)
    media_type_map = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "webp": "image/webp",
    }
    media_type = media_type_map.get(ext, "image/jpeg")
    b64 = base64.b64encode(file_bytes).decode("utf-8")
    return {
        "type": "image",
        "source": {
            "type": "base64",
            "media_type": media_type,
            "data": b64,
        }
    }


def process_uploaded_file(uploaded_file) -> dict:
    """
    アップロードファイルを処理し、結果をdictで返す。

    Returns:
        {
            "filename": str,
            "file_type": str,        # "pdf" / "image" / "docx" / "text"
            "text": str | None,      # 抽出テキスト（画像以外）
            "image_data": dict|None, # Claude Vision用データ（画像のみ）
            "success": bool,
            "error": str | None,
        }
    """
    filename = uploaded_file.name
    ext = get_file_extension(filename)
    file_bytes = uploaded_file.read()
    uploaded_file.seek(0)  # 念のためリセット

    result = {
        "filename": filename,
        "file_type": "",
        "text": None,
        "image_data": None,
        "success": False,
        "error": None,
    }

    try:
        if ext == "pdf":
            result["file_type"] = "pdf"
            result["text"] = extract_text_from_pdf(io.BytesIO(file_bytes))
            result["success"] = bool(result["text"])
            if not result["success"]:
                result["error"] = "PDFからテキストを抽出できませんでした"

        elif ext in IMAGE_EXTENSIONS:
            result["file_type"] = "image"
            result["image_data"] = image_to_base64(file_bytes, filename)
            result["success"] = True

        elif ext == "docx":
            result["file_type"] = "docx"
            result["text"] = extract_text_from_docx(file_bytes)
            result["success"] = bool(result["text"])
            if not result["success"]:
                result["error"] = "Wordファイルからテキストを抽出できませんでした"

        elif ext in ("txt", "csv"):
            result["file_type"] = "text"
            try:
                result["text"] = file_bytes.decode("utf-8")
            except UnicodeDecodeError:
                result["text"] = file_bytes.decode("latin-1", errors="replace")
            result["success"] = bool(result["text"])

        else:
            result["error"] = f"未対応のファイル形式です: .{ext}"

    except Exception as e:
        result["error"] = str(e)

    return result
