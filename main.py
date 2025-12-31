import streamlit as st
import yfinance as yf
import pandas as pd

# 1. 페이지 설정
st.set_page_config(page_title="Global ETF Analyzer", layout="wide")

# 2. 사이드바: 실시간 환율 (미국 투자 시 필수 체크)
st.sidebar.header("💱 실시간 환율")
exchange_rate = yf.Ticker("USDKRW=X").history(period="1d")['Close'].iloc[-1]
st.sidebar.metric("원/달러 환율", f"{exchange_rate:,.2f}원")

# 3. 메인 화면: 시장 지표
st.title("📊 미국-한국 핵심 ETF 모니터")

# 분석할 ETF 리스트 (미국 & 한국)
etf_targets = {
    "미국 S&P500 (SPY)": "SPY",
    "미국 나스닥100 (QQQ)": "QQQ",
    "미국 반도체 (SOXX)": "SOXX",
    "한국 코스피200 (069500.KS)": "069500.KS",
    "한국 코스닥150 (229200.KS)": "229200.KS",
    "한국 2차전지 (364980.KS)": "364980.KS"
}

@st.cache_data(ttl=3600)
def analyze_etfs():
    results = []
    for name, ticker in etf_targets.items():
        stock = yf.Ticker(ticker)
        df = stock.history(period="1y")
        if df.empty: continue
        
        current = df['Close'].iloc[-1]
        high = df['High'].max()
        mdd = ((current - high) / high) * 100
        results.append({"ETF 명칭": name, "현재가": round(current, 2), "전고점 대비 하락률": round(mdd, 2)})
    return pd.DataFrame(results)

etf_df = analyze_etfs()

# 4. 저평가(많이 하락한) ETF 추천
st.subheader("🎯 현재 가장 많이 하락한(세일 중) ETF TOP 3")
top3 = etf_df.sort_values(by="전고점 대비 하락률").head(3)

cols = st.columns(3)
for i, (idx, row) in enumerate(top3.iterrows()):
    with cols[i]:
        st.warning(f"**TOP {i+1}: {row['ETF 명칭']}**")
        st.write(f"현재가: {row['현재가']}")
        st.write(f"하락률: {row['전고점 대비 하락률']}%")

st.divider()

# 5. 전체 ETF 현황 테이블
st.subheader("📈 전체 ETF 상세 현황")
st.dataframe(etf_df, use_container_width=True)

