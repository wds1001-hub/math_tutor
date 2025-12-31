import streamlit as st
import google.generativeai as genai
from PIL import Image

# 1. 보안 설정: Secrets에서 키 가져오기
try:
    API_KEY = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=API_KEY)
except:
    st.error("API 키를 찾을 수 없습니다. Streamlit Secrets 설정을 확인해주세요.")

# 페이지 설정
st.set_page_config(page_title="별이 선생님 수학 튜터", page_icon="✨")
st.title("✨ 별이 선생님의 중1 수학 교실")

# 2. [수정] 사용 가능한 모델 자동 찾기 함수
@st.cache_resource
def load_model():
    try:
        # 내 API 키로 사용 가능한 모델 목록 확인
        models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
        
        # 1.5 flash -> 1.5 pro 순서로 시도
        for target in ['models/gemini-1.5-flash-latest', 'models/gemini-1.5-flash', 'models/gemini-pro']:
            if target in models:
                return genai.GenerativeModel(target)
        
        # 목록에 있는 첫 번째 모델이라도 반환
        return genai.GenerativeModel(models[0])
    except Exception as e:
        # 리스트 조회가 안 될 경우 기본값
        return genai.GenerativeModel('gemini-1.5-flash')

model = load_model()

# 페르소나 설정
SYSTEM_PROMPT = """너는 중학교 1학년 수학 선생님이야. 
1. $, \, { } 같은 컴퓨터 수식 기호는 절대 쓰지 마.
2. 분수는 '3분의 1' 또는 '1/3'로, 곱셈/나눗셈은 ×, ÷ 기호를 사용해줘.
3. x, y 대신 '어떤 수'라고 불러줘. 친절하게 단계별로 설명해줘."""

# UI 구성
menu = st.sidebar.selectbox("메뉴", ["채팅 질문", "사진 질문"])

if menu == "채팅 질문":
    question = st.text_input("문제를 입력하세요:")
    if st.button("풀어주세요!"):
        with st.spinner("선생님이 생각 중..."):
            try:
                response = model.generate_content(f"{SYSTEM_PROMPT}\n\n질문: {question}")
                st.success("풀이 완료!")
                st.write(response.text)
            except Exception as e:
                st.error(f"오류가 발생했어요: {e}")

elif menu == "사진 질문":
    uploaded_file = st.file_uploader("수학 문제 사진을 올려주세요", type=['jpg', 'jpeg', 'png'])
    if uploaded_file is not None:
        img = Image.open(uploaded_file).convert("RGB")
        st.image(img, caption="올린 사진", use_container_width=True)
        if st.button("사진 분석 시작"):
            with st.spinner("선생님이 사진을 보고 있어요..."):
                try:
                    # 이미지 전송 시에도 모델 자동 선택 적용
                    response = model.generate_content([SYSTEM_PROMPT, img, "이 사진의 문제를 쉬운 기호로 풀어줘."])
                    st.write(response.text)
                except Exception as e:
                    st.error(f"사진 분석 중 오류가 났어요. 모델을 변경해보세요. 상세: {e}")
