import httpx
import plotly.express as px
import streamlit as st

API_URL = "http://127.0.0.1:8001"


def fetch_portfolio() -> dict:
    resp = httpx.get(f"{API_URL}/api/portfolio", timeout=10)
    resp.raise_for_status()
    return resp.json()


def render() -> None:
    st.title("Портфель")

    st.button("Обновить данные", on_click=sync_data)

    try:
        data = fetch_portfolio()
    except httpx.HTTPError:
        st.error("Не удалось получить портфель. Запущен ли API (make api)?")
        return

    st.subheader(data["name"])

    with st.form("strategy_form"):
        strategy = st.text_area("Стратегия", value=data["strategy"])
        submitted = st.form_submit_button("Сохранить стратегию")
    if submitted:
        save_strategy(strategy)
        st.rerun()

    positions = data["positions"]
    if not positions:
        st.info("Позиций пока нет. Нажмите «Обновить данные».")
        return

    rows = [
        {
            "Символ": p["symbol"],
            "Название": p["name"],
            "Кол-во": p["quantity"],
            "Ср. цена": p["avg_price"],
            "Тек. цена": p["last_price"],
            "Доходность %": p["return"],
        }
        for p in positions
    ]
    st.dataframe(rows)

    chart = px.pie(
        positions,
        names="symbol",
        values="share",
        title="Распределение по активам",
    )
    st.plotly_chart(chart)


def sync_data() -> None:
    try:
        resp = httpx.post(f"{API_URL}/api/sync", timeout=30)
        resp.raise_for_status()
        st.success("Данные обновлены")
    except httpx.HTTPError:
        st.error("Не удалось обновить данные с брокера")


def save_strategy(strategy: str) -> None:
    try:
        resp = httpx.put(
            f"{API_URL}/api/portfolio",
            json={"strategy": strategy},
            timeout=10,
        )
        resp.raise_for_status()
    except httpx.HTTPError:
        st.error("Не удалось сохранить стратегию")
