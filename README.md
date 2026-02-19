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

## 사용법
```bash
python serial_to_sheet.py <이미지폴더> -o 결과파일.csv
```

### 예시
```bash
python serial_to_sheet.py ./photos -o ./output/serial_numbers.csv
python serial_to_sheet.py ./photos -o ./output/serial_numbers.xlsx --lang eng --psm 6
```

## 옵션
- `--lang`: Tesseract 언어 코드 (`eng`, `kor+eng` 등)
- `--psm`: OCR 페이지 세그먼트 모드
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

## 참고
- 이미지가 흐리거나 반사가 심하면 인식률이 떨어질 수 있습니다.
- 장비마다 시리얼번호 패턴이 다르면 `--regex`를 조정하면 정확도가 올라갑니다.
