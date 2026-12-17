import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="智谱 GLM-4-Flash 助手", page_icon="🤖")
st.title("🤖 我的第一个 AI 助手")
st.caption("使用智谱AI 免费模型 GLM-4-Flash")

# 在侧边栏输入 API Key
with st.sidebar:
    st.header("设置")
    api_key = st.text_input("请输入智谱 API Key", type="password")
    st.markdown("还没有 Key？去 [智谱开放平台](https://open.bigmodel.cn) 创建")

# 初始化对话记录
if "messages" not in st.session_state:
    st.session_state.messages = []

# 显示历史消息
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 聊天输入框
prompt = st.chat_input("输入你想问的问题...")

if prompt:
    if not api_key:
        st.warning("请先在左侧输入你的 API Key")
        st.stop()

    # 显示用户消息
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 调用智谱AI（OpenAI 兼容接口）
    try:
        client = OpenAI(
            api_key=api_key,
            base_url="https://open.bigmodel.cn/api/paas/v4/"
        )

        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                response = client.chat.completions.create(
                    model="glm-4-flash",   # 免费模型
                    messages=[
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.messages
                    ]
                )
                reply = response.choices[0].message.content
                st.markdown(reply)

        st.session_state.messages.append({"role": "assistant", "content": reply})

    except Exception as e:
        st.error(f"调用出错：{e}")