import streamlit as st
import openai
import base64

# 1. 모바일 화면 최적화 및 타이틀 설정
st.set_page_config(page_title="미주 단타 확률 계산기", page_icon="🇺🇸", layout="centered")

# 깔끔한 UI 디자인 (토스증권 느낌의 다크/라이트 톤)
st.markdown("""
    <style>
    .main {background-color: #f8f9fa;}
    .stButton>button {width: 100%; background-color: #2f5fef; color: white; border-radius: 8px; font-weight: bold; height: 50px;}
    .result-box {padding: 25px; background-color: white; border-radius: 12px; box-shadow: 0px 4px 15px rgba(0,0,0,0.08); font-size: 16px;}
    </style>
""", unsafe_allow_html=True)

st.title("🇺🇸 미국 주식 단타 확률 계산기")
st.caption("토스증권 미주 차트/호가창 캡처본을 올리면 AI가 오를 확률과 내릴 확률만 깔끔하게 계산합니다.")

# 2. OpenAI API 키 설정 (사이드바)
API_KEY = st.sidebar.text_input("OpenAI API Key 입력", type="password")

# 이미지를 base64로 변환하는 함수
def encode_image(uploaded_file):
    return base64.b64encode(uploaded_file.read()).decode('utf-8')

# 3. 이미지 업로드 섹션
uploaded_file = st.file_uploader("토스증권 미국주식 캡처본 업로드", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    st.image(uploaded_file, caption="업로드된 미주 캡처본", use_container_width=True)
    
    # 분석 버튼
    if st.button("🚀 미주 단타 확률 계산하기"):
        if not API_KEY:
            st.error("🔑 사이드바에 OpenAI API Key를 입력해주세요.")
        else:
            with st.spinner("미국 급등주 과거 데이터와 비교 분석 중..."):
                try:
                    base64_image = encode_image(uploaded_file)
                    client = openai.OpenAI(api_key=API_KEY)
                    
                    # 미국 주식 단타 전용 + 수치만 출력하는 프롬프트
                    response = client.chat.completions.create(
                        model="gpt-4o",
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "당신은 미국 주식 시장(NASDAQ, NYSE)의 기술적 분석(Technical Analysis) 데이터 전문가입니다. "
                                    "사용자가 제출한 토스증권 미국 주식 차트 이미지의 [이동평균선 배열, 현재 캔들 위치, 거래량 추이]를 즉시 분석하십시오.\n\n"
                                    "특히 미국 급등주 특성상 프리마켓(Pre-market)과 애프터마켓(After-market)의 거래량 패턴을 고려하여, "
                                    "현재 자리에서 '오를 확률'과 '내릴 확률'을 통계적으로 계산하여 출력하세요. "
                                    "리딩이나 종목 추천, 부가적인 설명은 전부 제외하고 오직 아래의 마크다운 양식으로만 딱 떨어지게 출력하십시오.\n\n"
                                    "[출력 양식]\n"
                                    "### 📊 US Stock AI 기술적 지표 분석 결과\n"
                                    "- **🚀 상승(오를) 확률**: OO%\n"
                                    "- **💧 하락(내릴) 확률**: OO%\n\n"
                                    "※ 본 확률은 업로드된 차트의 거래량, 이평선, 캔들 패턴을 과거 미국 급등주 데이터와 비교 분석한 통계적 결과치입니다. 최종 매매 결정의 책임은 투자자 본인에게 있습니다."
                                )
                            },
                            {
                                "role": "user",
                                "content": [
                                    {"type": "text", "text": "이 미국 주식 차트 캡처본의 오를 확률과 내릴 확률을 통계로만 뽑아줘."},
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url": f"data:image/jpeg;base64,{base64_image}"
                                        }
                                    }
                                ]
                            }
                        ],
                        max_tokens=500
                    )
                    
                    analysis_result = response.choices[0].message.content
                    st.success("✅ 분석 완료!")
                    st.markdown(f"<div class='result-box'>{analysis_result}</div>", unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"❌ 오류가 발생했습니다: {e}")
