#!/usr/bin/env python3
"""사진에서 시리얼 번호를 OCR로 추출해 시트(CSV/XLSX)에 기록하는 CLI 도구."""

from __future__ import annotations

import argparse
import csv
import importlib.util
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

SERIAL_REGEX = re.compile(r"\b[A-Z0-9][A-Z0-9\-]{5,}\b")
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}


@dataclass
class ExtractionResult:
    image_name: str
    serial_number: str


def iter_images(folder: Path) -> Iterable[Path]:
    for path in sorted(folder.iterdir()):
        if path.is_file() and path.suffix.lower() in VALID_EXTENSIONS:
            yield path


def normalize_token(token: str) -> str:
    return token.strip().upper().replace("_", "-")


def extract_serial(text: str, pattern: re.Pattern[str]) -> str:
    candidates = [normalize_token(m.group(0)) for m in pattern.finditer(text.upper())]
    if not candidates:
        return "NOT_FOUND"
    return sorted(candidates, key=lambda x: (len(x), x), reverse=True)[0]


def ensure_module(module_name: str, install_message: str) -> None:
    if importlib.util.find_spec(module_name) is None:
        raise SystemExit(install_message)


def run_ocr(image_path: Path, lang: str, psm: int, pattern: re.Pattern[str]) -> ExtractionResult:
    ensure_module("PIL", "Pillow가 설치되어 있지 않습니다. `pip install -r requirements.txt`를 먼저 실행하세요.")
    ensure_module("pytesseract", "pytesseract가 설치되어 있지 않습니다. `pip install -r requirements.txt`를 먼저 실행하세요.")

    from PIL import Image
    import pytesseract

    image = Image.open(image_path)
    custom_config = f"--psm {psm}"
    text = pytesseract.image_to_string(image, lang=lang, config=custom_config)
    serial = extract_serial(text, pattern)
    return ExtractionResult(image_name=image_path.name, serial_number=serial)


def write_csv(results: Sequence[ExtractionResult], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["image_name", "serial_number"])
        for item in results:
            writer.writerow([item.image_name, item.serial_number])


def write_xlsx(results: Sequence[ExtractionResult], output_path: Path) -> None:
    ensure_module("openpyxl", "XLSX 출력을 위해 openpyxl이 필요합니다. `pip install -r requirements.txt`를 실행하세요.")
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "Serials"
    ws.append(["image_name", "serial_number"])
    for item in results:
        ws.append([item.image_name, item.serial_number])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="사진 폴더에서 장비 시리얼번호를 OCR로 읽어 시트(CSV/XLSX)에 자동 입력합니다."
    )
    parser.add_argument("input_dir", type=Path, help="이미지 폴더 경로")
    parser.add_argument("-o", "--output", type=Path, default=Path("serial_numbers.csv"), help="출력 파일 경로")
    parser.add_argument("--lang", default="eng", help="Tesseract 언어 코드 (기본: eng)")
    parser.add_argument("--psm", type=int, default=6, help="Tesseract 페이지 세그먼트 모드 (기본: 6)")
    parser.add_argument(
        "--regex",
        default=SERIAL_REGEX.pattern,
        help="시리얼 번호 추출용 정규식 (기본: 영문/숫자/하이픈 6자 이상)",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_dir: Path = args.input_dir

    if not input_dir.exists() or not input_dir.is_dir():
        print(f"입력 폴더를 찾을 수 없습니다: {input_dir}", file=sys.stderr)
        return 1

    pattern = re.compile(args.regex)
    images = list(iter_images(input_dir))
    if not images:
        print("처리할 이미지가 없습니다.", file=sys.stderr)
        return 1

    results = [run_ocr(image_path, args.lang, args.psm, pattern) for image_path in images]

    output_path: Path = args.output
    suffix = output_path.suffix.lower()
    if suffix == ".xlsx":
        write_xlsx(results, output_path)
    else:
        if suffix != ".csv":
            output_path = output_path.with_suffix(".csv")
        write_csv(results, output_path)

    found = sum(1 for r in results if r.serial_number != "NOT_FOUND")
    print(f"완료: {len(results)}개 이미지 처리 / 시리얼 발견 {found}개")
    print(f"출력 파일: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
