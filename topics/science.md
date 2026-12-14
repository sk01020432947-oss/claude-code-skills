# 과학·바이오·데이터 분석 (15개)

## 설치

**Claude Code 채팅창에 아래 한 줄을 붙여 넣습니다.**

```
https://github.com/sk01020432947-oss/claude-code-skills/blob/main/topics/science.md 를 읽고, 거기 적힌 스킬을 모두 ~/.claude/skills/ 에 설치해줘
```

클로드가 할 일: 아래 명령으로 이 주제의 스킬 폴더만 내려받아 `~/.claude/skills/`에 복사한다(Windows는 `%USERPROFILE%\.claude\skills\`). 같은 이름의 스킬이 이미 있으면 덮어쓰지 않는다. 끝나면 설치한 스킬 수를 알려 주고 Claude Code를 다시 시작하라고 안내한다.

```bash
rm -rf /tmp/ccs-science && git clone --depth 1 --filter=blob:none --sparse https://github.com/sk01020432947-oss/claude-code-skills.git /tmp/ccs-science && cd /tmp/ccs-science && git sparse-checkout set skills/arbor skills/database-lookup skills/experiment-design skills/experimental-design skills/exploratory-data-analysis skills/geopandas skills/matplotlib skills/networkx skills/polars skills/scientific-visualization skills/scikit-learn skills/seaborn skills/statistical-analysis skills/statistical-power skills/statsmodels && mkdir -p ~/.claude/skills && cp -Rn skills/. ~/.claude/skills/; ls skills | wc -l
```

외부 오픈소스에서 온 스킬은 각 `SKILL.md`의 license·저자 표기를 따릅니다.

## 수록 스킬

| 스킬 | 기능 | 부르는 말 |
|---|---|---|
| [arbor](../skills/arbor) | Applies Arbor Hypothesis Tree Refinement to research artifacts with repeatable evaluators, including model training, agent harnesses, data s<br>반복 가능한 평가기가 있는 연구 산출물(모델 학습, 에이전트 하네스, 데이터 합성, 벤치마크 최적화 등)에 Arbor Hypothesis Tree Refinement를 적용한다. 다중 실험 연구 실행에 지속형 가설, 격리된 실험, 증거 전파, 홀드아웃 |  |
| [database-lookup](../skills/database-lookup) | Queries documented public database APIs with explicit endpoints, filters, pagination, and provenance. Used when a scientific, regulatory, fi<br>명시적 엔드포인트, 필터, 페이지네이션, 출처 정보를 갖춰 문서화된 공개 데이터베이스 API를 질의한다. 과학·규제·금융 등 데이터베이스에 근거한 사실을 일반 지식으로 추론하지 않고 지정된 출처에서 재현 가능하게 가져와야 할 때 사용. |  |
| [experiment-design](../skills/experiment-design) | 특허 출원용 실시예·비교예·측정법 설계 절차. 진보성 주장(구조 차이, 반대 교시, 예측하지 못한 효과, 수치 범위의 임계 의미)과 기재 요건을 뒷받침할 시험을 설계하고, 결과에 따라 청구항을 어떻게 조정할지 미리 정한다. 시험 계획, 실시예 설계,  |  |
| [experimental-design](../skills/experimental-design) | Designs experiments and studies BEFORE data is collected — choosing a design, randomizing, blocking, and laying out treatment combinations s<br>데이터 수집 전에 실험과 연구를 설계한다 — 설계 선택, 무작위화, 블로킹, 처리 조합 배치로 결과를 해석 가능하게 만든다. 누군가 연구를 계획하거나, 대상/샘플을 그룹에 배정하는 방법을 묻거나, 무작위화, 블로킹, 층화, 대조군, 요인 또는 부분 요 | how should I set up this experiment·how do I avoid confounding·, or |
| [exploratory-data-analysis](../skills/exploratory-data-analysis) | Performs bounded, local exploratory analysis of explicitly supported scientific files. Supports redacted CSV/TSV/JSON profiles; optional Num<br>명시적으로 지원되는 과학 파일에 대해 범위가 제한된 로컬 탐색적 분석을 수행한다. 비식별 처리된 CSV/TSV/JSON 프로필, 선택적 NumPy·HDF5·FASTA/FASTQ·기본 이미지 메타데이터 검사, 결측·누수 감사, 이상치·변환 민감도, 엄밀 |  |
| [geopandas](../skills/geopandas) | Guidance and local audit tools for Python workflows that directly use GeoPandas GeoSeries, GeoDataFrame, spatial operations, or vector-data <br>GeoPandas GeoSeries, GeoDataFrame, 공간 연산, 벡터 데이터 I/O를 직접 사용하는 Python 워크플로용 지침과 로컬 감사 도구. |  |
| [matplotlib](../skills/matplotlib) | Creates and customizes scientific plots with Matplotlib. Used for fine-grained control over plot elements, novel plot types, and scientific <br>차트·그래프 |  |
| [networkx](../skills/networkx) | Creates, analyzes, and visualizes complex networks and graphs in Python with NetworkX. Use when working with network/graph data structures, <br>NetworkX로 Python에서 복잡 네트워크와 그래프를 생성·분석·시각화한다. 네트워크·그래프 자료구조 작업, 그래프 알고리즘(최단 경로, 중심성, 군집) 계산, 커뮤니티 탐지, 합성 네트워크(무작위, 척도 없는, 좁은 세상) 생성, 그래프 파일  |  |
| [polars](../skills/polars) | High-performance DataFrame library for Python ETL, analytics, and pandas migration. It supports expression-based data manipulation with lazy<br>Python ETL, 분석, pandas 이전을 위한 고성능 DataFrame 라이브러리. 지연 쿼리 최적화를 갖춘 표현식 기반 데이터 조작, 병렬 실행, 스트리밍 외부 메모리 처리, Arrow 상호운용, 선택적 GPU 실행을 지원. |  |
| [scientific-visualization](../skills/scientific-visualization) | Creates and audits truthful, accessible, publication-ready scientific figures with Matplotlib, Seaborn, or Plotly. Use it for figure design,<br>Matplotlib, Seaborn, Plotly로 사실에 충실하고 접근성 있으며 출판 수준인 과학 그림을 만들고 감사한다. 그림 디자인, 다중 패널 레이아웃, 불확실성·결측 데이터 표시, 색상·대비 검토, 이미지 메타데이터 검증, 학술지 내보내기 계 |  |
| [scikit-learn](../skills/scikit-learn) | Supports machine learning in Python with scikit-learn. Applies when working with supervised learning (classification, regression), unsupervi<br>scikit-learn으로 Python 머신러닝을 지원한다. 지도 학습(분류, 회귀), 비지도 학습(클러스터링, 차원 축소), 모델 평가, 하이퍼파라미터 튜닝, 전처리, ML 파이프라인 구축 작업에 적용. 알고리즘, 전처리 기법, 파이프라인, 모범 사 |  |
| [seaborn](../skills/seaborn) | Creates Seaborn statistical visualizations with pandas integration for distributions, relationships, categorical comparisons, regression dis<br>pandas와 연동해 분포, 관계, 범주 비교, 회귀 표시, 쌍 그림, 히트맵 등 Seaborn 통계 시각화를 만든다. 명시적 집계, 불확실성, 결측 데이터 처리와 함께 함수 인터페이스와 objects 인터페이스를 지원. 정적 탐색 그래프에 가장 적합 |  |
| [statistical-analysis](../skills/statistical-analysis) | Guided statistical analysis for research data - test selection, assumption checking, effect sizes, power analysis, Bayesian alternatives, an<br>연구 데이터를 위한 안내형 통계 분석. 검정 선택, 가정 점검, 효과 크기, 검정력 분석, 베이지안 대안, APA 형식 보고. 사용자가 집단 비교, 가설 검정, 실험·설문 데이터 분석, 통계 가정 점검, 필요 표본 크기 계산, 결과 작성을 원할 때 특 |  |
| [statistical-power](../skills/statistical-power) | Calculates sample sizes and statistical power for study planning. Applies when someone asks "how many subjects/samples/replicates do I need"<br>연구 계획을 위한 표본 크기와 통계적 검정력을 계산한다. "how many subjects/samples/replicates do I need"를 묻거나, 사전 검정력 분석, 최소 검출 효과(MDE), 검정력 곡선을 원하거나, 연구비 신청·IRB 프로 | 80% power·power analysis |
| [statsmodels](../skills/statsmodels) | Fits and diagnoses Python statistical models including OLS, GLM, discrete and mixed models, ARIMA and SARIMAX. Supports coefficient inferenc<br>OLS, GLM, 이산·혼합 모델, ARIMA, SARIMAX 등 Python 통계 모델을 적합하고 진단한다. 명시적 설계·불확실성 점검과 함께 계수 추론, 한계 효과, 모델 비교, 시계열 예측을 지원. 계량경제학과 통계 모델링에 사용. APA 보고를 |  |
