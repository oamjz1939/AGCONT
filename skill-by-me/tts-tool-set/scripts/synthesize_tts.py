#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Edge TTS 语音合成脚本。

接收文本或文本文件，自动清洗并分段异步合成 MP3 音频，支持失败退避重试与防覆盖命名。
音色、语速等听感参数固定写在文件顶部配置区，不通过命令行参数修改。
"""

import argparse
import asyncio
import os
import re
import sys
from pathlib import Path
from typing import List, Tuple

sys.dont_write_bytecode = True

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

# 确保可导入同目录下的 clean_text 模块
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    import edge_tts
except ImportError:
    edge_tts = None

from clean_text import split_text_into_chunks

# ==============================================================================
# 用户配置区（如需修改音色、语速或分段参数，请直接编辑此处）
# ==============================================================================
DEFAULT_VOICE: str = "zh-CN-YunyangNeural"
DEFAULT_RATE: int = 0        # 语速百分比，如 10 表示 +10%，-10 表示 -10%
DEFAULT_PITCH: int = 0       # 音调赫兹，如 5 表示 +5Hz
DEFAULT_VOLUME: int = 0      # 音量百分比，如 10 表示 +10%
MAX_CHUNK_CHARS: int = 350   # 单次请求最大字符数
MAX_RETRY_COUNT: int = 3     # 单段失败最大重试次数
RETRY_BACKOFF_SECONDS: float = 1.0
CHARS_PER_SECOND_ESTIMATE: float = 4.2


def format_param_rate(rate_percent: int) -> str:
    sign = "+" if rate_percent >= 0 else ""
    return f"{sign}{rate_percent}%"


def format_param_pitch(pitch_hz: int) -> str:
    sign = "+" if pitch_hz >= 0 else ""
    return f"{sign}{pitch_hz}Hz"


def format_param_volume(volume_percent: int) -> str:
    sign = "+" if volume_percent >= 0 else ""
    return f"{sign}{volume_percent}%"


def format_duration(seconds: float) -> str:
    total_sec = max(1, int(round(seconds)))
    if total_sec < 60:
        return f"{total_sec}s"
    mins = total_sec // 60
    secs = total_sec % 60
    return f"{mins}m {secs:02d}s"


def resolve_output_path(raw_output: str) -> Path:
    """规范化目标 MP3 路径，若同名文件已存在则自动顺延 _new 后缀，避免覆盖。"""
    raw_path = Path(raw_output).expanduser()
    if raw_path.exists() and raw_path.is_dir():
        raise ValueError(f"Output path must be a file path, not a directory: {raw_path.resolve()}")

    parent = raw_path.parent.resolve()
    raw_name = raw_path.name
    stem = raw_name[:-4] if raw_name.lower().endswith(".mp3") else raw_name
    stem = re.sub(r'[\x00-\x1f\\/:*?"<>|]', "_", stem).strip(" .")
    if not stem:
        stem = "audio_output"

    base_dest = parent / f"{stem}.mp3"
    if not base_dest.exists():
        return base_dest

    candidate = parent / f"{stem}_new.mp3"
    if not candidate.exists():
        return candidate

    counter = 2
    while True:
        candidate = parent / f"{stem}_new_{counter}.mp3"
        if not candidate.exists():
            return candidate
        counter += 1


def format_error_guidance(error_msg: str) -> str:
    err_lower = error_msg.lower()
    if "403" in err_lower or "forbidden" in err_lower:
        return f"{error_msg} (Hint: upgrade edge-tts or retry later / check network)"
    if "429" in err_lower or "too many requests" in err_lower:
        return f"{error_msg} (Hint: rate limited, retry later)"
    if "ssl" in err_lower or "certificate" in err_lower:
        return f"{error_msg} (Hint: check SSL certificates or proxy)"
    if any(k in err_lower for k in ("handshake", "connector", "connection", "timeout", "reset")):
        return f"{error_msg} (Hint: check network or proxy connection)"
    if "voice" in err_lower or "invalid" in err_lower:
        return f"{error_msg} (Hint: check DEFAULT_VOICE configuration)"
    return error_msg


async def _synthesize_single_chunk(
    chunk_text: str,
    voice: str,
    rate_str: str,
    pitch_str: str,
    volume_str: str,
) -> Tuple[bool, bytes, float, str]:
    last_err = ""
    for attempt in range(1, MAX_RETRY_COUNT + 1):
        try:
            communicate = edge_tts.Communicate(
                text=chunk_text,
                voice=voice,
                rate=rate_str,
                pitch=pitch_str,
                volume=volume_str,
            )
            audio_parts: List[bytes] = []
            chunk_duration_ms = 0

            async for message in communicate.stream():
                msg_type = message.get("type")
                if msg_type == "audio":
                    data = message.get("data")
                    if data:
                        audio_parts.append(data)
                elif msg_type == "WordBoundary":
                    offset_ms = message.get("offset", 0) // 10000
                    duration_ms = message.get("duration", 0) // 10000
                    chunk_duration_ms = max(chunk_duration_ms, offset_ms + duration_ms)

            combined_audio = b"".join(audio_parts)
            if not combined_audio:
                raise RuntimeError("No audio data received from Edge TTS service.")

            duration_seconds = (
                chunk_duration_ms / 1000.0
                if chunk_duration_ms > 0
                else len(chunk_text) / CHARS_PER_SECOND_ESTIMATE
            )
            return True, combined_audio, duration_seconds, ""

        except Exception as exc:
            last_err = str(exc) or type(exc).__name__
            if attempt < MAX_RETRY_COUNT:
                await asyncio.sleep(RETRY_BACKOFF_SECONDS * attempt)
            else:
                return False, b"", 0.0, last_err

    return False, b"", 0.0, last_err or "Max retry count exceeded."


async def synthesize_chunks_to_file(
    chunks: List[str],
    output_path: Path,
) -> Tuple[bool, float, str]:
    rate_str = format_param_rate(DEFAULT_RATE)
    pitch_str = format_param_pitch(DEFAULT_PITCH)
    volume_str = format_param_volume(DEFAULT_VOLUME)

    temp_path = output_path.with_name(f".{output_path.name}.part")
    file_handle = None
    total_duration_seconds = 0.0

    def cleanup_temp() -> None:
        nonlocal file_handle
        if file_handle is not None:
            try:
                file_handle.close()
            except Exception:
                pass
            file_handle = None
        if temp_path.exists():
            try:
                temp_path.unlink()
            except Exception:
                pass

    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        if temp_path.exists():
            temp_path.unlink()
        file_handle = open(temp_path, "wb")

        total_chunks = len(chunks)
        for idx, chunk in enumerate(chunks, start=1):
            success, chunk_audio, chunk_duration, err = await _synthesize_single_chunk(
                chunk_text=chunk,
                voice=DEFAULT_VOICE,
                rate_str=rate_str,
                pitch_str=pitch_str,
                volume_str=volume_str,
            )
            if not success:
                cleanup_temp()
                raw_err = f"Failed at chunk {idx}/{total_chunks}: {err}"
                return False, 0.0, format_error_guidance(raw_err)

            file_handle.write(chunk_audio)
            file_handle.flush()
            total_duration_seconds += chunk_duration

        file_handle.close()
        file_handle = None
        os.replace(temp_path, output_path)
        return True, total_duration_seconds, ""

    except BaseException as exc:
        cleanup_temp()
        if isinstance(exc, KeyboardInterrupt):
            raise
        return False, 0.0, format_error_guidance(str(exc))
    finally:
        cleanup_temp()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Synthesize text into MP3 using Edge TTS.")
    source_group = parser.add_mutually_exclusive_group(required=True)
    source_group.add_argument(
        "-i",
        "--input",
        help="Input UTF-8 text or markdown file path.",
    )
    source_group.add_argument(
        "-t",
        "--text",
        help="Direct text content to synthesize.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        help="Target MP3 output file path.",
    )
    parser.add_argument(
        "--no-clean",
        action="store_true",
        help="Skip Markdown cleaning if input text was already cleaned.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    if edge_tts is None:
        print(
            "ERROR: Missing dependency 'edge-tts'. Run: pip install -r requirements.txt",
            file=sys.stderr,
        )
        return 1

    if args.input:
        input_path = Path(args.input).expanduser().resolve()
        if not input_path.exists() or not input_path.is_file():
            print(f"ERROR: Input file not found: {input_path}", file=sys.stderr)
            return 1
        try:
            raw_text = input_path.read_text(encoding="utf-8")
        except Exception as exc:
            print(f"ERROR: Failed to read input file: {exc}", file=sys.stderr)
            return 1
    else:
        raw_text = args.text or ""

    chunks = split_text_into_chunks(
        raw_text,
        max_chunk_len=MAX_CHUNK_CHARS,
        already_cleaned=args.no_clean,
    )
    if not chunks:
        print("ERROR: Content is empty after cleaning.", file=sys.stderr)
        return 1

    try:
        output_path = resolve_output_path(args.output)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    try:
        success, duration_sec, error_msg = asyncio.run(
            synthesize_chunks_to_file(chunks=chunks, output_path=output_path)
        )
    except KeyboardInterrupt:
        print("ERROR: Synthesis cancelled.", file=sys.stderr)
        return 130

    if not success:
        print(f"ERROR: {error_msg}", file=sys.stderr)
        return 1

    total_chars = sum(len(c) for c in chunks)
    duration_str = format_duration(duration_sec)
    print(f"OK | output={output_path} | duration={duration_str} | chunks={len(chunks)} | chars={total_chars}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
