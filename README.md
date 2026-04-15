# 법정동 단위 생활편의 입지 평가 스코어링 모델

공공·통계 데이터를 법정동 단위로 결합해 생활편의 인프라와 소비 접근성을 평가한 프로젝트입니다.  
지역 불균형을 시군구보다 더 세밀한 생활권 단위에서 진단하기 위해 시설, 교통, 교육, 소비, 디지털 지표를 통합하고 스코어링 모델을 설계했습니다.

## 문제 정의

지역 불균형은 보통 시군구 단위로 설명되지만 실제 생활 편의는 법정동 단위에서 크게 달라질 수 있습니다.  
본 프로젝트는 법정동별 생활편의 수준을 비교할 수 있는 지표 체계를 만들고, 소비 데이터 기반 가중치를 활용해 정책·입지·서비스 전략에 활용 가능한 평가 점수를 산출하는 것을 목표로 했습니다.

## 분석 흐름

1. **주소·행정구역 표준화**
   - 시설 및 교통 데이터의 주소를 법정동 기준으로 매핑
   - 행정동·법정동 코드 테이블을 활용해 지역 단위를 정렬

2. **지표 전처리**
   - 공공문화 인프라, 서비스 인프라, 교육, 교통, 디지털, 소비접근성 관련 지표를 법정동 단위로 집계
   - 인구 편차를 줄이기 위해 인구 대비 보정 지표를 생성

3. **정규화 및 스코어링**
   - Min-Max 정규화로 서로 다른 단위의 지표를 비교 가능하게 변환
   - 카테고리별 점수와 종합 생활편의 점수를 산출

4. **결과 해석**
   - 생활편의 점수가 낮은 지역을 도출
   - 지역 불균형 해소를 위한 정책·입지 관점의 개선 방향 제안

## 주요 지표

| 구분 | 예시 지표 |
| --- | --- |
| 소비접근성 | 대규모점포, 일반음식점 |
| 서비스 인프라 | 병원, 의원, 약국, 동물병원, 관광숙박, 미용업, 세탁업, 목욕탕, 헬스장 |
| 공공문화 인프라 | 공연장, 박물관·미술관, 영화관, 우체국, 주민센터, 공원 |
| 교육 | 초등학교, 중학교, 고등학교 |
| 교통 | 버스정류장, 버스터미널, 지하철, 철도역 |
| 디지털 | 배달앱 소비, 온라인 소비 |

## Repository Structure

```text
.
├─ README.md
├─ requirements.txt
├─ src/
│  ├─ preprocess.py        # 컬럼 정리, 인구 보정, 정규화 함수
│  ├─ scoring.py           # 카테고리 점수와 종합 점수 산출
│  └─ reporting.py         # 상·하위 지역 리포트 생성
├─ data/
│  ├─ sample/
│  │  └─ lawdong_indicator_sample.csv
│  └─ external/
│     └─ README.md
├─ docs/
│  ├─ data_sources.md
│  ├─ methodology.md
│  └─ data_dictionary.md
├─ reports/
│  ├─ public_data_location_scoring_report.pdf
│  ├─ cover.png
│  ├─ workflow.png
│  ├─ scoring_model.png
│  └─ map_result.png
└─ outputs/
```

## Quick Start

```bash
pip install -r requirements.txt
python src/scoring.py --input data/sample/lawdong_indicator_sample.csv --output outputs/sample_scores.csv
python src/reporting.py --input outputs/sample_scores.csv --output outputs/sample_rank_report.csv
```

## 공개 범위

원본 데이터에는 공개 범위가 다른 공공 데이터, 통계 데이터, 소비 데이터가 섞여 있어 GitHub에는 원자료를 포함하지 않았습니다.  
대신 프로젝트 구조를 설명할 수 있도록 샘플 데이터, 전처리·스코어링 코드, 비식별 보고서를 포함했습니다.

## Portfolio Point

이 프로젝트는 모델 성능 경쟁보다는 **데이터 기반 의사결정 지표 설계**에 초점을 둔 프로젝트입니다.  
법정동 단위 데이터 통합, 인구 보정, 정규화, 스코어링 모델링, 지도 시각화까지 연결해 공공정책 및 입지 평가 관점의 분석 산출물을 만들었습니다.
