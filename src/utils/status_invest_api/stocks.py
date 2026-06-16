from __future__ import annotations

import urllib.parse

import requests

from .headers import BASE_URL, COMMON_HEADERS, PAGE_HEADERS, TICKER_PRICE_HEADERS

# Filtros vazios compartilhados entre ações BR e EUA; o CategoryType varia.
_SEARCH_FILTERS = {
    "Sector": "",
    "SubSector": "",
    "Segment": "",
    "my_range": "0;25",
    "dy": {"Item1": None, "Item2": None},
    "p_L": {"Item1": None, "Item2": None},
    "p_VP": {"Item1": None, "Item2": None},
    "p_Ativo": {"Item1": None, "Item2": None},
    "margemBruta": {"Item1": None, "Item2": None},
    "margemEbit": {"Item1": None, "Item2": None},
    "margemLiquida": {"Item1": None, "Item2": None},
    "p_Ebit": {"Item1": None, "Item2": None},
    "eV_Ebit": {"Item1": None, "Item2": None},
    "dividaLiquidaEbit": {"Item1": None, "Item2": None},
    "dividaliquidaPatrimonioLiquido": {"Item1": None, "Item2": None},
    "p_SR": {"Item1": None, "Item2": None},
    "p_CapitalGiro": {"Item1": None, "Item2": None},
    "p_AtivoCirculante": {"Item1": None, "Item2": None},
    "roe": {"Item1": None, "Item2": None},
    "roic": {"Item1": None, "Item2": None},
    "roa": {"Item1": None, "Item2": None},
    "liquidezCorrente": {"Item1": None, "Item2": None},
    "pl_Ativo": {"Item1": None, "Item2": None},
    "passivo_Ativo": {"Item1": None, "Item2": None},
    "giroAtivos": {"Item1": None, "Item2": None},
    "receitas_Cagr5": {"Item1": None, "Item2": None},
    "lucros_Cagr5": {"Item1": None, "Item2": None},
    "liquidezMediaDiaria": {"Item1": None, "Item2": None},
}

_ADVANCED_SEARCH_URL = f"{BASE_URL}/category/advancedsearchresult"


def _advanced_search(category_type: int) -> list[dict]:
    import json

    params = {
        "search": json.dumps(_SEARCH_FILTERS, separators=(",", ":")),
        "CategoryType": category_type,
    }
    response = requests.get(
        _ADVANCED_SEARCH_URL,
        headers=COMMON_HEADERS,
        params=urllib.parse.urlencode(params),
    )
    response.raise_for_status()
    return response.json()


# ---------------------------------------------------------------------------
# Ações BR
# ---------------------------------------------------------------------------

def get_stocks_info() -> list[dict]:
    return _advanced_search(category_type=1)


def get_stock_historical_info(ticker: str) -> dict | None:
    response = requests.post(
        f"{BASE_URL}/acao/indicatorhistorical",
        headers=COMMON_HEADERS,
        data=urllib.parse.urlencode({"ticker": ticker, "time": 5}),
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("success"):
        return None
    return {item["key"]: item for item in data["data"]}


def get_stock_historical_price(ticker: str) -> list[dict] | None:
    response = requests.post(
        f"{BASE_URL}/acao/tickerprice",
        headers=TICKER_PRICE_HEADERS,
        data=urllib.parse.urlencode({"ticker": ticker, "type": 4, "currences[]": 1}),
    )
    response.raise_for_status()
    data = response.json()
    if not data or not data[0].get("prices"):
        return None
    return data[0]["prices"]


def get_stock_page_info(ticker: str) -> str:
    response = requests.get(
        f"{BASE_URL}/acoes/{ticker}",
        headers=PAGE_HEADERS,
    )
    response.raise_for_status()
    return response.text


# ---------------------------------------------------------------------------
# Ações EUA
# ---------------------------------------------------------------------------

def get_eua_stocks_info() -> list[dict]:
    return _advanced_search(category_type=12)


def get_eua_stock_historical_info(ticker: str) -> dict | None:
    ticker_lower = ticker.lower()
    response = requests.post(
        f"{BASE_URL}/stock/indicatorhistoricallist",
        headers=COMMON_HEADERS,
        data=urllib.parse.urlencode(
            {"codes[]": ticker_lower, "time": 5, "byQuarter": "false", "futureData": "false"}
        ),
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("success"):
        return None
    return {item["key"]: item for item in data["data"][ticker_lower]}


def get_eua_stock_historical_price(ticker: str) -> list[dict] | None:
    response = requests.post(
        f"{BASE_URL}/stock/tickerprice",
        headers=COMMON_HEADERS,
        data=urllib.parse.urlencode({"ticker": ticker, "type": 4, "currences[]": 2}),
    )
    response.raise_for_status()
    data = response.json()
    if not data or not data[0].get("prices"):
        return None
    return data[0]["prices"]


def get_eua_stock_page_info(ticker: str) -> str:
    response = requests.get(
        f"{BASE_URL}/acoes/eua/{ticker.lower()}",
        headers=PAGE_HEADERS,
    )
    response.raise_for_status()
    return response.text
