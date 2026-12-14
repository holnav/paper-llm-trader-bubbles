# 선행연구 검토 메모 (2026-12-13 작성)

확인 수준 표기
- **[본문 확인]** 원문 페이지(arXiv HTML 등)를 읽어 내용 확인 (일부 구간은 읽지 못함, 항목별로 표기)
- **[초록 확인]** 출판사·RePEc 등 공식 서지 페이지의 초록으로 확인
- **[서지만 확인]** 서지 정보만 확인, 내용은 2차 자료 → 논문에서 내용 인용 시 [확인 필요]

## A. 사람 실험시장의 버블 (배경)

1. **Smith, Suchanek & Williams (1988)**, *Econometrica* 56(5), 1119–1151. [초록 확인: econpapers.repec.org / econometricsociety.org]
   - 15기간 거래, 배당으로 정해지는 내재가치가 기간마다 줄어드는 설계. 22번 실험 중 14번에서 내재가치를 넘는 가격 버블과 폭락. 경험이 있으면 버블 확률이 줄지만 사라지지 않음. 초과 매수호가가 다음 가격 변화를 예측.
2. **Lei, Noussair & Plott (2001)**, *Econometrica* 69(4), 831–859. [초록 확인: econpapers]
   - 되팔아 차익을 얻는 투기가 불가능한 조건에서도 버블 발생 → "남들이 비합리적일 것이라는 믿음(공통지식 결여)"보다 행동 자체의 비합리성이 원인이라는 해석. 다른 할 일이 없어서 거래한다는 설명도 제시.
3. **Kirchler, Huber & Stöckl (2012)**, *AER* 102(2), 865–883. [초록 확인: ideas.repec.org]
   - 내재가치 하락 vs 일정, 현금/자산 비율 일정 vs 증가를 조작. 하락하는 내재가치에서 오가격 큼, 하락+현금 증가에서 과대평가. 설문에서 피험자가 하락하는 가치를 일정하다고 착각(혼동). "고갈되는 금광 주식"으로 맥락을 바꾸면 오가격 감소.
4. **Stöckl, Huber & Kirchler (2010)**, *Experimental Economics* 13(3), 284–298. [초록 확인: ideas.repec.org / econpapers]
   - 버블 지표 RAD(상대 절대 편차, 오가격), RD(상대 편차, 과대평가) 제안. 수식 세부는 원문 미확인 → 구현 시 working paper 원문으로 재확인 필요.
5. **Dufwenberg, Lindqvist & Moore (2005)**, *AER* 95(5), 1731–1737. [초록 확인: econpapers / ifn.se]
   - 경험 있는 거래자가 소수만 섞여도 버블이 크게 줄어듦.
6. **Palan (2013)**, *Journal of Economic Surveys* 27(3), 570–588. [서지만 확인] SSW 설계 문헌 리뷰.
7. **Hommes, Sonnemans, Tuinstra & van de Velden (2008)**, *JEBO* 67(1), 116–133. [초록 확인: econpapers / dare.uva.nl 설명]
   - 예측만 하는(learning-to-forecast) 양의 피드백 시장. 대부분의 시장에서 버블, 추세 추종 예측이 원인으로 해석.

## B. LLM 에이전트 시장 실험 (직접 비교 대상)

8. **Henning, Ojha, Spoon, Han & Camerer (2025)**, "LLM Agents Do Not Replicate Human Market Traders: Evidence from Experimental Finance", arXiv:2502.15800v3. [본문 확인, 부록 D.2·E–H 미확인]
   - SSW식 call market, **내재가치 일정(14)**, 30기간, 동일 LLM 20개. Claude-3.5 Sonnet, GPT-4o, GPT-3.5, Grok-2, Mistral-Large, Gemini 1.5 Pro.
   - Claude-3.5·GPT-4o는 내재가치 근처 "합리적" 가격, 일부 구형 모델은 사람 같은 버블. 사람보다 오차가 훨씬 작음.
   - 원인 설명은 전략 문장의 언어 분석(상관) 수준. 프롬프트 변형·학습 지식(오염) 점검 없음. 내재가치가 하락하는 원래 SSW 설계는 쓰지 않음.
9. **Ouyang & Sui (2026)**, "Dissecting AI Trading: Behavioral Finance and Market Bubbles", arXiv:2604.18373v1. [본문 확인, 부록 A·B와 일부 표 미확인]
   - SSW식 call market, **내재가치 일정(14)**, 20기간, 동일 모델 20개, LLM 14종. 모델 평균으로 초반 가치 초과·혹 모양 가격 경로, 모델별 차이 큼.
   - 원인: 외삽 기대가 매수-매도 호가 차이 피드백을 만든다는 해석. 편향을 부추기거나 억제하는 문구를 프롬프트에 넣어 인과 확인(편향 관련 문구를 직접 주입).
   - 오염: 학습 데이터에 SSW 설명이 있을 수 있음을 인정하나 시험은 안 함.
10. **Saxena, Pangallo, (Hommes), Caccioli & del Rio-Chanona (2026)**, "Machine Spirits: Speculation and Adaptation of LLM Agents in Asset Markets", arXiv:2604.18602. [본문 일부 확인(v1 앞부분), 결과표·부록은 요약만]
   - Hommes et al.(2008) 예측 시장 재현, 6명×50기간, LLM 15종(추론 강도 중간, temperature 1). 여러 모델이 사람과 비슷한 버블, 혼합 시장은 실행마다 결과 차이 큼.
   - 버블 정의: 가격이 내재가치의 5배를 3기간 연속 초과. 오염 점검(키워드·직접 질문) 실시했다고 요약됨 [확인 필요: 원문 B.9].
11. **del Rio-Chanona, Pangallo & Hommes (2025)**, arXiv:2505.07457. [초록 확인]
   - 피드백 시장에서 LLM이 사람처럼 제한적 합리성, 양/음 피드백 차이 재현. 행동 다양성은 사람보다 적음.
12. **Lopez-Lira (2025)**, "Can Large Language Models Trade?", arXiv:2504.10789v1. [본문 확인, 부록 A.1 미확인]
   - 연속 이중경매, GPT-4o, 가치투자자·모멘텀 등 **전략 페르소나를 프롬프트로 부여**. 버블 정의·정량 지표 없음. 가치보다 높게 시작하면 잘 안 내려온다는 관찰.

## C. 오염(학습 지식) 관련
13. "Take Caution in Using LLMs as Human Surrogates" (arXiv:2410.19599) [검색 요약만 → 확인 필요]: 고전 행동경제 실험 재현이 암기일 수 있음.
14. Lopez-Lira, Tang & Zhu, "The Memorization Problem" (arXiv:2504.14765) [검색 요약만 → 확인 필요].

## D. 빈틈 (이 연구가 보탤 수 있는 것)
- 확인한 LLM 시장 연구는 모두 **내재가치가 일정한** 설계(Henning, Ouyang & Sui)나 예측 시장(Machine Spirits)이다. 사람에게서 버블이 가장 잘 생기는 **원래 SSW의 하락 내재가치** 설계를 최신 모델로 돌린 것은 찾지 못함.
- 원인 확인이 언어 분석(상관)이거나, 편향 문구를 직접 넣는 방식(유도성 있음)이다. **문구는 그대로 두고 시장 규칙 하나만 바꾸는 비교**(투기 불가, 내재가치 직접 제시 등)로 사람 문헌의 원인 가설을 LLM에서 검증한 것은 찾지 못함.
- 오염을 **행동으로** 시험한 연구(실험의 정체를 알려 줬을 때 행동이 바뀌는지)는 찾지 못함.
- 2026년 말 Claude 모델(Sonnet 5.5) 결과는 없음.
