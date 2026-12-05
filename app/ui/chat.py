import httpx
import streamlit as st

API_URL = "http://127.0.0.1:8001"


def render() -> None:
    st.title("ИИ-помощник")

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
            if message["role"] == "assistant" and "metrics" in message:
                metrics = message["metrics"]
                st.caption(
                    f"Модель: {metrics['model']} · "
                    f"токены: {metrics['prompt_tokens']}+{metrics['completion_tokens']} · "
                    f"{metrics['duration_ms']} мс"
                )

    question = st.chat_input("Спросите о своём портфеле")
    if not question:
        return

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    try:
        resp = httpx.post(
            f"{API_URL}/api/chat",
            json={"question": question},
            timeout=60,
        )
        resp.raise_for_status()
        result = resp.json()
    except httpx.HTTPError as exc:
        detail = getattr(exc, "response", None)
        text = detail.json().get("detail", "Не удалось получить ответ") if detail is not None else "Не удалось получить ответ"
        st.session_state.messages.append({"role": "assistant", "content": text})
        with st.chat_message("assistant"):
            st.error(text)
        return

    answer = result.get("answer") or ""
    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "metrics": result}
    )
    with st.chat_message("assistant"):
        st.write(answer)
        st.caption(
            f"Модель: {result['model']} · "
            f"токены: {result['prompt_tokens']}+{result['completion_tokens']} · "
            f"{result['duration_ms']} мс"
        )
