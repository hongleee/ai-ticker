import streamlit as st
import yfinance as yf
import google.generativeai as genai

# 1. 앱 기본 화면 설정
st.title("📈 주식 뉴스 AI 분석기")
api_key = st.sidebar.text_input("Gemini API Key를 입력하세요", type="password")

# 2. 사용자로부터 티커 입력받기
ticker_input = st.text_input("분석할 주식 티커를 입력하세요 (예: AAPL, TSLA, NVDA):").upper()

if st.button("뉴스 분석 시작") and ticker_input:
    if not api_key:
        st.warning("좌측 사이드바에 API 키를 먼저 입력해 주세요.")
    else:
        try:
            # AI 모델 설정
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash')

            st.info(f"'{ticker_input}' 종목의 최신 뉴스를 가져오는 중입니다...")
            
            # 3. 주식 뉴스 가져오기
            stock = yf.Ticker(ticker_input)
            news_items = stock.news[:5]  # 최근 뉴스 5개 수집

            if not news_items:
                st.error("최근 뉴스를 찾을 수 없습니다. 티커를 다시 확인해 주세요.")
            else:
                # 뉴스 텍스트 정리
                news_summary = ""
                for news in news_items:
                    title = news.get('title', '')
                    publisher = news.get('publisher', '')
                    news_summary += f"- 제목: {title} (출처: {publisher})\n"

                # 4. AI 분석 요청 프롬프트 작성
                prompt = f"""
                당신은 전문 주식 애널리스트입니다. 아래 제공된 '{ticker_input}'의 최근 뉴스 항목들을 바탕으로 투자 분석 보고서를 작성해 주세요.

                [최근 뉴스 데이터]
                {news_summary}

                [답변 양식]
                1. **투자의견**: (매수 / 매도 / 보유 / 관망 중 하나만 명확히 선택)
                2. **주요 뉴스 호재 및 악재 요약**: (3줄 이내 간결하게 작성)
                3. **전문가 분석 및 전망**: (뉴스 기반 향후 흐름 예측)
                """

                # 5. AI 분석 진행 및 결과 출력
                with st.spinner("AI가 뉴스를 분석하고 있습니다..."):
                    response = model.generate_content(prompt)

                st.success("분석이 완료되었습니다!")
                st.markdown(response.text)

        except Exception as e:
            st.error(f"분석 중 오류가 발생했습니다: {e}")