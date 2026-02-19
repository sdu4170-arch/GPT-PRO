# 사진 속 장비 시리얼번호 자동 기입 프로그램

이미지 폴더에 있는 장비 사진에서 OCR로 시리얼번호를 추출하고, 결과를 CSV/XLSX 시트로 자동 저장하는 CLI 도구입니다.

## 기능
- JPG/PNG/BMP/TIFF/WEBP 이미지 일괄 처리
- Tesseract OCR로 텍스트 인식
- 정규식으로 시리얼번호 후보 자동 추출
- `CSV` 또는 `XLSX` 출력 지원

## 설치
1. Python 3.10+ 권장
2. Tesseract OCR 엔진 설치
   - Ubuntu: `sudo apt-get install tesseract-ocr`
   - macOS: `brew install tesseract`
3. 파이썬 의존성 설치

```bash
pip install -r requirements.txt
```

## 빠른 시작 (처음 쓰는 경우)
1. 장비 사진을 한 폴더에 모읍니다. (예: `./photos`)
2. 아래 명령어를 실행합니다.

```bash
python serial_to_sheet.py ./photos -o ./output/serial_numbers.csv
```

3. 완료 메시지가 나오면 `./output/serial_numbers.csv` 파일을 엽니다.

예상 출력:
```text
완료: 20개 이미지 처리 / 시리얼 발견 16개
출력 파일: output/serial_numbers.csv
```

## 사용법
```bash
python serial_to_sheet.py <이미지폴더> -o 결과파일.csv
```

### 자주 쓰는 예시
```bash
# CSV로 저장
python serial_to_sheet.py ./photos -o ./output/serial_numbers.csv

# 엑셀(xlsx)로 저장
python serial_to_sheet.py ./photos -o ./output/serial_numbers.xlsx

# 한국어+영어 OCR로 시도
python serial_to_sheet.py ./photos -o ./output/serial_numbers.csv --lang kor+eng

# 시리얼 패턴 직접 지정 (예: 대문자+숫자 8~14자)
python serial_to_sheet.py ./photos -o ./output/serial_numbers.csv --regex "\\b[A-Z0-9]{8,14}\\b"
```

## 옵션
- `--lang`: Tesseract 언어 코드 (`eng`, `kor+eng` 등)
- `--psm`: OCR 페이지 세그먼트 모드 (기본: `6`)
- `--regex`: 시리얼번호 추출용 정규식 커스텀

기본 정규식:
```regex
\b[A-Z0-9][A-Z0-9\-]{5,}\b
```

## 출력 형식
| image_name | serial_number |
|---|---|
| photo_001.jpg | AB12C-98XYZ |
| photo_002.jpg | NOT_FOUND |

## 자주 발생하는 문제
- `처리할 이미지가 없습니다.`
  - 이미지 확장자가 지원 형식(`.jpg`, `.png` 등)인지 확인하세요.
  - 입력 경로가 폴더인지 확인하세요.
- 시리얼이 `NOT_FOUND`로 많이 나옴
  - 사진 해상도/초점을 개선해 다시 촬영해보세요.
  - `--lang`, `--regex` 옵션을 장비 라벨 형태에 맞게 조정하세요.

## 참고
- 이미지가 흐리거나 반사가 심하면 인식률이 떨어질 수 있습니다.
- 장비마다 시리얼번호 패턴이 다르면 `--regex`를 조정하면 정확도가 올라갑니다.
