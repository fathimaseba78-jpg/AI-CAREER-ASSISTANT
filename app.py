import streamlit as st
from pypdf import PdfReader
from datetime import datetime
import google.generativeai as genai
from dotenv import load_dotenv
import os
load_dotenv()
genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")

)
model = genai.GenerativeModel("gemini-2.5-flash")
uploaded_file = st.file_uploader("upload resume",type=["pdf"])
def calculator(expression):
    try:
        return eval(expression)
    except:
        return "invalid calculation"
def current_time():
    return datetime.now().strftime("%H:%M:%S")

def read_resume(uploaded_file):
    if uploaded_file is not None:
        reader = PdfReader(uploaded_file)
        text=""
    
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
             text +=page.extract_text()
        return text
    
    return None
def evaluate_answer(answer):
        score = min(len(answer)//20,10)
        return f"quality score:{score}/10"
st.title("AI CAREER ASSISTANT")
if "messages" not in st.session_state:
    st.session_state.messages =[]

question = st.text_input("ask a question")
if not question:
       st.warning("please enter a question")
if question:
   st.session_state.messages.append(f"User:{question}")
if st.button("submit"):
    blocked_words =["hack","password","crack"]
    if any(word in question.lower() for word in blocked_words):
       st.error("sorry i can't help with that questions.")
       st.stop()
    if question.lower()=="what time is it":
        st.write(current_time())
    elif any(op in question for op in ["+","-","*","/"]):
        st.write(calculator(question))
    else:
        resume_text = read_resume(uploaded_file)
        if resume_text:
            history = "\n".join(st.session_state.messages)
            prompt = f"""
            Conversation History:
            {history}
            Resume:
            {resume_text}
            Question:
            {question}
            Answer using the conversation history and resume information
            """
            response = model.generate_content(prompt)
            st.write(response.text)
            st.write(evaluate_answer(response.text))
            st.session_state.messages.append(f"Assistant:{response.text}")
        else:
            response = model.generate_content(question)
            st.write(response.text)
            st.write(evaluate_answer(response.text))
            st.session_state.messages.append(f"Assistant:{response.text}")



    