#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文本清洗与智能切分脚本。

清理 Markdown 语法和不利于朗读的格式符号，并按标点与字数上限切分文本。
保留代码块中的文字内容，仅移除代码块围栏标记。
"""

import argparse
import re
import sys
from pathlib import Path
from typing import List

sys.dont_write_bytecode = True

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

# ==============================================================================
# 用户配置区（如需修改默认分段字数，请直接编辑此处）
# ==============================================================================
DEFAULT_MAX_CHARS: int = 350

# 断句标点正则
PRIMARY_SPLIT_PATTERN: str = r"([。！？!?\n]+)"
SECONDARY_SPLIT_PATTERN: str = r"([；;，,、—]+)"


def clean_text_for_tts(text: str) -> str:
    """清理 Markdown 语法及冗余符号，保留代码块内部文字与正常书面标点。"""
    if not text:
        return ""

    processed = text.replace("\r\n", "\n").replace("\r", "\n")

    # 1. 移除文首 YAML frontmatter
    processed = re.sub(r"\A---\n[\s\S]*?\n---(?:\n|$)", "", processed)

    # 2. 移除代码块围栏标记 (```lang 或 ```)，保留里面的文字内容
    processed = re.sub(r"^[ \t]*```[a-zA-Z0-9_-]*[ \t]*$", "", processed, flags=re.MULTILINE)
    processed = re.sub(r"```[a-zA-Z0-9_-]*", "", processed)

    # 3. 移除图片与链接标记：![alt](url) -> alt，[text](url) -> text
    processed = re.sub(r"!\[(.*?)\]\([^)]*\)", r"\1", processed)
    processed = re.sub(r"\[(.*?)\]\([^)]*\)", r"\1", processed)

    # 4. 移除自动链接 (<http...>) 与裸露 URL
    processed = re.sub(r"<https?://[^>]+>", "", processed)
    processed = re.sub(r"https?://\S+", "", processed)

    # 5. 移除 HTML 标签
    processed = re.sub(r"<[^>]+>", "", processed)

    # 6. 逐行处理块级 Markdown 语法
    lines = processed.split("\n")
    cleaned_lines: List[str] = []

    for line in lines:
        stripped = line.strip()

        # 跳过水平分割线
        if re.match(r"^[-*_]{3,}$", stripped):
            continue

        # 跳过 Markdown 表格对齐分隔行 (如 | --- | :---: |)
        if re.match(r"^\|?[\s:]*-{3,}[\s:]*(\|[\s:]*-{3,}[\s:]*)+\|?$", stripped):
            continue

        # 移除标题符号 (#)
        line = re.sub(r"^\s*#+\s*", "", line)

        # 移除引用符号 (>)
        line = re.sub(r"^\s*>+\s*", "", line)

        # 移除任务列表状态 (- [ ] / - [x])
        line = re.sub(r"^\s*[-*+]\s+\[[ xX]\]\s*", "", line)

        # 移除无序列表符号 (- / * / +)
        line = re.sub(r"^\s*[-*+]\s+", "", line)

        # 替换表格竖线为空格
        if "|" in line:
            line = re.sub(r"\s*\|\s*", " ", line).strip()

        cleaned_lines.append(line)

    processed = "\n".join(cleaned_lines)

    # 7. 清理行内样式标记
    processed = re.sub(r"~~(.*?)~~", r"\1", processed)
    processed = re.sub(r"`([^`]+)`", r"\1", processed)
    processed = processed.replace("`", "")
    processed = re.sub(r"_+([^_\n]+)_+", r"\1", processed)
    processed = processed.replace("*", "")

    # 8. 清理中文字符之间的多余空格和过多空行
    processed = re.sub(r"(?<=[\u4e00-\u9fa5])[ \t]+(?=[\u4e00-\u9fa5])", "", processed)
    processed = re.sub(r"[ \t]+", " ", processed)
    processed = re.sub(r"\n{3,}", "\n\n", processed)

    return processed.strip()


def _split_with_delimiters(text: str, pattern: str) -> List[str]:
    """按标点正则切分文本，并将标点保留在对应分句末尾。"""
    raw_parts = re.split(pattern, text)
    combined: List[str] = []
    for i in range(0, len(raw_parts) - 1, 2):
        chunk = raw_parts[i] + raw_parts[i + 1]
        if chunk.strip():
            combined.append(chunk.strip())
    if len(raw_parts) % 2 == 1 and raw_parts[-1].strip():
        combined.append(raw_parts[-1].strip())
    return combined


def split_text_into_chunks(
    text: str,
    max_chunk_len: int = DEFAULT_MAX_CHARS,
    already_cleaned: bool = False,
) -> List[str]:
    """按标点与字数上限智能切分长文本，保留自然朗读韵律。"""
    clean_text = text.strip() if already_cleaned else clean_text_for_tts(text)
    if not clean_text:
        return []

    paragraphs = [p.strip() for p in clean_text.split("\n") if p.strip()]
    if not paragraphs:
        return []

    para_chunks: List[str] = []
    for para in paragraphs:
        if len(para) <= max_chunk_len:
            para_chunks.append(para)
            continue

        primary_sentences = _split_with_delimiters(para, PRIMARY_SPLIT_PATTERN)
        if not primary_sentences:
            primary_sentences = [para]

        refined_sentences: List[str] = []
        for ps in primary_sentences:
            if len(ps) <= max_chunk_len:
                refined_sentences.append(ps)
            else:
                secondary_sentences = _split_with_delimiters(ps, SECONDARY_SPLIT_PATTERN)
                if not secondary_sentences:
                    secondary_sentences = [ps]
                for ss in secondary_sentences:
                    if len(ss) <= max_chunk_len:
                        refined_sentences.append(ss)
                    else:
                        for k in range(0, len(ss), max_chunk_len):
                            part = ss[k : k + max_chunk_len].strip()
                            if part:
                                refined_sentences.append(part)

        current_p_buf = ""
        for sentence in refined_sentences:
            if not current_p_buf:
                current_p_buf = sentence
            else:
                sep = (
                    " "
                    if (
                        current_p_buf[-1] in ".!?,;:"
                        and sentence
                        and sentence[0].isascii()
                        and sentence[0].isalnum()
                    )
                    else ""
                )
                if len(current_p_buf) + len(sep) + len(sentence) <= max_chunk_len:
                    current_p_buf += sep + sentence
                else:
                    para_chunks.append(current_p_buf)
                    current_p_buf = sentence
        if current_p_buf:
            para_chunks.append(current_p_buf)

    final_chunks: List[str] = []
    current_chunk = ""
    for p_chunk in para_chunks:
        if not current_chunk:
            current_chunk = p_chunk
        elif len(current_chunk) + len(p_chunk) + 1 <= max_chunk_len:
            current_chunk += "\n" + p_chunk
        else:
            final_chunks.append(current_chunk)
            current_chunk = p_chunk

    if current_chunk:
        final_chunks.append(current_chunk)

    return final_chunks if final_chunks else [clean_text]


def resolve_output_path(raw_output: str) -> Path:
    """规范化输出文件路径，若同名文件已存在则自动顺延 _new 后缀，避免覆盖。"""
    raw_path = Path(raw_output).expanduser()
    if raw_path.exists() and raw_path.is_dir():
        raise ValueError(f"Output path must be a file path, not a directory: {raw_path.resolve()}")

    parent = raw_path.parent.resolve()
    raw_name = raw_path.name
    suffix = Path(raw_name).suffix
    stem = raw_name[: -len(suffix)] if suffix else raw_name
    stem = re.sub(r'[\x00-\x1f\\/:*?"<>|]', "_", stem).strip(" .")
    if not stem:
        stem = "cleaned_output"

    base_dest = parent / f"{stem}{suffix}"
    if not base_dest.exists():
        return base_dest

    candidate = parent / f"{stem}_new{suffix}"
    if not candidate.exists():
        return candidate

    counter = 2
    while True:
        candidate = parent / f"{stem}_new_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Clean and segment text for TTS.")
    parser.add_argument(
        "-i",
        "--input",
        required=True,
        help="Input UTF-8 text or markdown file path.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Output file path for cleaned and segmented text.",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=DEFAULT_MAX_CHARS,
        help=f"Maximum characters per segment (default: {DEFAULT_MAX_CHARS}).",
    )
    parser.add_argument(
        "--blank-line",
        action="store_true",
        help="Separate output segments with a blank line.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.max_chars <= 0:
        print("ERROR: --max-chars must be a positive integer.", file=sys.stderr)
        return 1

    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists() or not input_path.is_file():
        print(f"ERROR: Input file not found: {input_path}", file=sys.stderr)
        return 1

    try:
        raw_text = input_path.read_text(encoding="utf-8")
    except Exception as exc:
        print(f"ERROR: Failed to read input file: {exc}", file=sys.stderr)
        return 1

    chunks = split_text_into_chunks(raw_text, max_chunk_len=args.max_chars)
    if not chunks:
        print("ERROR: Content is empty after cleaning.", file=sys.stderr)
        return 1

    sep = "\n\n" if args.blank_line else "\n"
    output_text = sep.join(chunks)

    try:
        output_path = resolve_output_path(args.output)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(output_text, encoding="utf-8")
    except Exception as exc:
        print(f"ERROR: Failed to write output file: {exc}", file=sys.stderr)
        return 1

    total_chars = sum(len(c) for c in chunks)
    print(f"OK | output={output_path} | chunks={len(chunks)} | chars={total_chars}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
