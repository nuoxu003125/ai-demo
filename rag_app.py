import re
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="我的 RAG 知识库助手", page_icon="📚")
st.title("📚 简易 RAG 问答助手")
st.caption("上传/粘贴文本 → 切块 → 关键词检索 Top3 → 拼进提示词 → GLM-4-Flash 回答")

with st.sidebar:
    st.header("设置")
    api_key = st.text_input("请输入智谱 API Key", type="password")
    st.markdown("还没有 Key？去 [智谱开放平台](https://open.bigmodel.cn) 创建")

DEFAULT_TEXT = """人工智能（AI）是研究如何让机器模拟人类智能的学科。
RAG（检索增强生成）的核心流程是：先检索相关文本片段，再把片段拼进提示词，让大模型基于片段回答。
Streamlit 是一个用 Python 快速构建数据网页的框架，适合做 AI 应用演示。
智谱AI 提供了兼容 OpenAI 格式的接口，其中 glm-4-flash 是免费模型。
本项目部署在 Streamlit Community Cloud 上，可以通过公网链接访问。"""

uploaded_file = st.file_uploader("上传你的 .txt 笔记/文档（可选）", type=["txt"])

if uploaded_file is not None:
    doc_text = uploaded_file.getvalue().decode("utf-8", errors="ignore")
    st.success(f"已读取文件：{uploaded_file.name}（共 {len(doc_text)} 个字符）")
    with st.expander("预览已上传文本（前 800 字）"):
        st.text(doc_text[:800] + ("..." if len(doc_text) > 800 else ""))
else:
    doc_text = st.text_area("或者直接粘贴知识文本（笔记/说明）", value=DEFAULT_TEXT, height=180)


def split_text(text, max_len=80):
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    chunks, cur = [], ""
    for p in paragraphs:
        sents = [s.strip() for s in re.split(r"(?<=[。！？.!?])", p) if s.strip()]
        for sent in sents:
            if len(cur) + len(sent) <= max_len:
                cur += sent
            else:
                if cur:
                    chunks.append(cur)
                cur = sent
    if cur:
        chunks.append(cur)
    return chunks


def tokenize(s):
    s = s.lower()
    words = re.findall(r"[a-z0-9_]+", s)
    cjk = re.findall(r"[\u4e00-\u9fff]", s)
    bigrams = [cjk[i] + cjk[i + 1] for i in range(len(cjk) - 1)]
    return set(words + cjk + bigrams)


def retrieve_chunks(question, chunks, top_k=3):
    q_tokens = tokenize(question)
    scored = []
    for chunk in chunks:
        c_tokens = tokenize(chunk)
        score = len(q_tokens & c_tokens)
        scored.append((score, chunk))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for s, c in scored[:top_k] if s > 0] or chunks[:top_k]


question = st.text_input("输入你的问题：", value="RAG 的核心流程是什么？")

if st.button("开始回答"):
    if not api_key:
        st.warning("请先在左侧输入 API Key")
        st.stop()
    if not doc_text.strip():
        st.warning("请先上传 txt 或粘贴知识文本")
        st.stop()

    clean_key = api_key.strip().encode("ascii", "ignore").decode("ascii")

    chunks = split_text(doc_text)
    top_chunks = retrieve_chunks(question, chunks, top_k=3)
    context = "\n\n".join(top_chunks)

    st.caption(f"文本被切成了 {len(chunks)} 个片段，本次命中前 {len(top_chunks)} 个。")
    with st.expander("查看命中的参考片段"):
        for i, c in enumerate(top_chunks, 1):
            st.markdown(f"**片段 {i}：** {c}")

    system_prompt = """你是一个知识库问答助手。
请仅根据下面提供的【参考资料】回答用户问题；如果资料里没有答案，就明确说“资料中没有相关信息”，不要编造。"""

    user_prompt = f"""【参考资料】
{context}

【用户问题】
{question}"""

    try:
        client = OpenAI(
            api_key=clean_key,
            base_url="https://open.bigmodel.cn/api/paas/v4/"
        )
        with st.spinner("检索并回答中..."):
            response = client.chat.completions.create(
                model="glm-4-flash",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.1
            )
        st.markdown(response.choices[0].message.content)
    except Exception as e:
        st.error(f"调用出错：{e}")
