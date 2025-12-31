import streamlit as st
import google.generativeai as genai
from PIL import Image
import os

# 1. 보안 설정: Streamlit의 Secrets 기능에서 API 키를 가져옵니다.
# (나중에 웹 배포 설정에서 입력할 예정입니다)
API_KEY = st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=API_KEY)

# 페이지 설정
st.set_page_config(page_title="별이 선생님 수학 튜터", page_icon="✨")
st.title("✨ 별이 선생님의 중1 수학 교실")
st.write("문제를 글로 쓰거나 사진을 찍어서 올려주세요!")

# 모델 초기화
model = genai.GenerativeModel('gemini-1.5-flash')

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
            response = model.generate_content(f"{SYSTEM_PROMPT}\n\n질문: {question}")
            st.success("풀이 완료!")
            st.write(response.text)

elif menu == "사진 질문":
    uploaded_file = st.file_uploader("수학 문제 사진을 올려주세요", type=['jpg', 'jpeg', 'png'])
    if uploaded_file is not None:
        img = Image.open(uploaded_file)
        st.image(img, caption="올린 사진", use_container_width=True)
        if st.button("사진 분석 시작"):
            with st.spinner("선생님이 사진을 보고 있어요..."):
                response = model.generate_content([SYSTEM_PROMPT, img, "이 사진의 문제를 쉬운 기호로 풀어줘."])
                st.write(response.text)