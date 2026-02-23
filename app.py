from openai import OpenAI
import streamlit as st
from streamlit_js_eval import streamlit_js_eval

st.set_page_config(page_title="Streamlit Chat", page_icon=":speech_balloon:")
st.title("Chatbot")

if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count = 0
if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False



def complete_setup():
    st.session_state.setup_complete = True

def show_feedback():
    st.session_state.feedback_shown = True


if not st.session_state.setup_complete:

    st. subheader("Personal information", divider="rainbow")

    if "name" not in st.session_state:
        st.session_state["name"] = ""
    if "experience" not in st.session_state:
        st.session_state["experience"] = ""
    if "skills" not in st.session_state:
        st.session_state["skills"] = ""

    st.session_state["name"] = st.text_input(label = "Name", max_chars = 40, value = st.session_state["name"], placeholder = "Enter your name")

    st.session_state["experience"] = st.text_area(label = "Experience", value = st.session_state["experience"], height = None, max_chars = 200, placeholder = "Describe your experience")

    st.session_state["skills"] = st.text_area(label = "Skills", value = st.session_state["skills"], height = None, max_chars = 200, placeholder = "List your skills")

    # st.write(f"**Name: {st.session_state['name']}")
    # st.write(f"**Experience: {st.session_state['experience']}")
    # st.write(f"**Skills: {st.session_state['skills']}")

    st.subheader("Company and Position", divider = "rainbow")

    if "level" not in st.session_state:
        st.session_state["level"] = "Junior"
    if "position" not in st.session_state:
        st.session_state["position"] = "AI Engineer"
    if "company" not in st.session_state:
        st.session_state["company"] = "Tesla"

    col1, col2 = st.columns(2)
    with col1:
        st.session_state["level"] = st.radio(
            "Level",
            key = "visibility",
            options = ["Junior", "Mid", "Senior"],
        )

    with col2:
        st.session_state["position"] = st.selectbox(
            "Position",
            ("AI Engineer", "Software Engineer", "DevOps Engineer")
        )

    st.session_state["company"] = st.selectbox(
        "Company",
        ("Tesla", "Netflix", "Google", "Apple")
    )


    # st.write(f"** Your information : {st.session_state["level"]}  {st.session_state["position"]}  {st.session_state["company"]}")


    if st.button("Start Interview", on_click=complete_setup):
        st.write("Setup complete. Starting interview...")




if st.session_state.setup_complete and not st.session_state.feedback_shown and not st.session_state.chat_complete:

    st.info(
        """
        Start by introducing yourself.
        """,
        icon="👋",
    )

    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])

    if "openai_model" not in st.session_state:
        st.session_state["openai_model"] = "gpt-4o"

    if not st.session_state.messages:
        st.session_state.messages = [{
            "role": "system", 
            "content": (f"You are an HR employee that interviews an interviewwee called {st.session_state['name']} with experience {st.session_state['experience']} and skills {st.session_state['skills']}. You should interview them for the position {st.session_state['level']} {st.session_state['position']} at the company {st.session_state['company']}.")
        }]

    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])


    # 화면 하단에 사용자가 글을 쓸 수 있게 채팅 입력창을 만든다
    # := 는 사용자가 입력을 하고 '엔터'를 누르면 prompt 변수에 입력한 글이 저장되고 동시에 
    # if문이 실행됨
    if st.session_state.user_message_count < 5:
        if prompt := st.chat_input("Your answer.", max_chars=1000):
            # Streamlit은 페이지가 새로고침될 때 데이터가 날아가는데, 이를 방지하기 위해
            # 사용자가 보낸 메시지를 {"role": "user", "content": prompt} 형태의 딕셔너리로 만들어
            # 전체 대화 목록 끝에 append 한다
            st.session_state.messages.append({"role": "user", "content": prompt})
            # Streamlit 전용 채팅 버블 컨테이너를 만든다
            with st.chat_message("user"):
                # 입력한 prompt 내용을 채팅 버블 안에 출력
                st.markdown(prompt)

            if st.session_state.user_message_count < 4:
                # Streamlit AI 전용 채팅 버블을 만든다
                with st.chat_message("assistant"):
                    # OpenAI API 호출하여 답변 요청하는 부분
                    stream = client.chat.completions.create(
                        model = st.session_state["openai_model"],
                        # Python의 컴프리헨션 문법임,,
                        # new_messages = [] 만들고
                        # for m in st.session_state.messages 돌면서 
                        # "role"과 "content" 키에 각각 m["role"], m["content"] 값을 넣어서 딕셔너리 형태로 만들고
                        # new_messages 리스트에 append 하는것과 똑같은 동작함
                        messages = [
                            {"role": m["role"], "content": m["content"]}
                            for m in st.session_state.messages
                        ],
                        stream = True,
                    )
                    response = st.write_stream(stream)
                st.session_state.messages.append({"role": "assistant", "content": response})
            st.session_state.user_message_count += 1
    
    if st.session_state.user_message_count >= 5:
        st.session_state.chat_complete = True

if st.session_state.chat_complete and not st.session_state.feedback_shown:
    if st.button("Get Feedback", on_click=show_feedback):
        st.write("Fetching feedback...")

if st.session_state.feedback_shown:
    st.subheader("Feedback")

    conversation_history = "\n".join([f"{msg['role']} : {msg['content']}" for msg in st.session_state.messages])

    feedback_client = OpenAI(api_key = st.secrets["OPENAI_API_KEY"])

    feedback_completion = feedback_client.chat.completions.create(
        model="gpt-4o",
        messages = [
            {
                "role": "system", "content" : """You are a helpful tool that provides feedback on an interviewee performance.
                Before the Feedback give a scope of 1 to 10.
                Follow this format:
                Overall Score: //Your score
                Feedback: //Here you put your feedback
                Give only the feedback do not ask any additional questions.
                """},
            {"role": "user", "content": f"This is the interview you need to evaluate. Keep in mind that you are only a tool. And you shouldn't engage in any conversation: {conversation_history}"}
        ]
    )

    # 결과값의 시각화
    # 아래 코드가 API 호출 결과로 받은 방대한 JSON 데이터 중 우리가 보고 싶은 부분만 추출해서 보여준다,,
    st.write(feedback_completion.choices[0].message.content)


    if st.button("Restart Interview", type="primary"):
        streamlit_js_eval(js_expressions="parent.window.location.reload()")