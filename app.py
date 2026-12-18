import json
import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="简历匹配器", page_icon="📄")
st.title("📄 简历打分器")
st.caption("使用智谱免费模型 GLM-4-Flash · 输出结构化 JSON")

with st.sidebar:
    st.header("设置")
    api_key = st.text_input("请输入智谱 API Key", type="password")

resume = st.text_area("粘贴简历内容", height=180)
jd = st.text_area("粘贴岗位描述 JD", height=180)

if st.button("开始匹配分析"):
    if not api_key:
        st.warning("请先在左侧输入 API Key")
        st.stop()
    if not resume or not jd:
        st.warning("请同时填写简历和岗位描述")
        st.stop()

    system_prompt = """你是一个简历分析助手。
请根据用户的简历和岗位描述，给出匹配分数（0-100）和缺失关键词列表。
严格只输出一个JSON对象，不要输出Markdown代码块或额外解释。
JSON格式：
{
  "match_score": 0到100的整数,
  "missing_keywords": ["关键词1", "关键词2"],
  "summary": "一句话总结"
}"""

    user_content = f"【简历】\n{resume}\n\n【岗位描述JD】\n{jd}"

    try:
        client = OpenAI(
            api_key=api_key.strip(),
            base_url="https://open.bigmodel.cn/api/paas/v4/"
        )
        with st.spinner("分析中..."):
            response = client.chat.completions.create(
                model="glm-4-flash",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                temperature=0.1
            )
        content = response.choices[0].message.content.strip()
        cleaned = content.removeprefix("```json").removesuffix("```").strip()

        try:
            data = json.loads(cleaned)
            st.success(f"匹配分数：{data.get('match_score')} / 100")
            st.write("**缺失关键词：**", data.get("missing_keywords"))
            st.write("**总结：**", data.get("summary"))
            with st.expander("查看原始 JSON"):
                st.code(json.dumps(data, ensure_ascii=False, indent=2), language="json")
        except json.JSONDecodeError:
            st.warning("模型输出不是标准 JSON，原始内容如下：")
            st.code(content)

    except Exception as e:
        st.error(f"调用出错：{e}")
