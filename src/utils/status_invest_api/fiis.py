from __future__ import annotations

import json
import urllib.parse

import requests

from .headers import BASE_URL, COMMON_HEADERS, PAGE_HEADERS

_SEARCH_FILTERS = {
    "Sector": "",
    "SubSector": "",
    "Segment": "",
    "my_range": "0;25",
    "dy": {"Item1": None, "Item2": None},
    "p_VP": {"Item1": None, "Item2": None},
    "p_Ativo": {"Item1": None, "Item2": None},
    "percentualAtivos": {"Item1": None, "Item2": None},
    "percentualCaixa": {"Item1": None, "Item2": None},
    "abatimentos": {"Item1": None, "Item2": None},
    "p_Caixa": {"Item1": None, "Item2": None},
    "valorPatrimonialCota": {"Item1": None, "Item2": None},
    "cVm": {"Item1": None, "Item2": None},
    "liquidezmediadiaria": {"Item1": None, "Item2": None},
    "numeroCotas": {"Item1": None, "Item2": None},
    "numeroFundos": {"Item1": None, "Item2": None},
    "numeroAtivos": {"Item1": None, "Item2": None},
}

_ADVANCED_SEARCH_URL = f"{BASE_URL}/category/advancedsearchresult"


def get_fiis_info() -> list[dict]:
    params = urllib.parse.urlencode({
        "search": json.dumps(_SEARCH_FILTERS, separators=(",", ":")),
        "CategoryType": 2,
    })
    response = requests.get(
        _ADVANCED_SEARCH_URL,
        headers=COMMON_HEADERS,
        params=params,
    )
    response.raise_for_status()
    return response.json()


def get_fii_historical_info(ticker: str) -> dict | None:
    response = requests.post(
        f"{BASE_URL}/fii/indicatorhistorical",
        headers=COMMON_HEADERS,
        data=urllib.parse.urlencode({"ticker": ticker, "time": 5}),
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("success"):
        return None
    return {item["key"]: item for item in data["data"]}


def get_fii_historical_price(ticker: str) -> list[dict] | None:
    response = requests.post(
        f"{BASE_URL}/fii/tickerprice",
        headers=COMMON_HEADERS,
        data=urllib.parse.urlencode({"ticker": ticker, "type": 4, "currences[]": 1}),
    )
    response.raise_for_status()
    data = response.json()
    if not data or not data[0].get("prices"):
        return None
    return data[0]["prices"]


def get_fii_page_info(ticker: str) -> str:
    response = requests.get(
        f"{BASE_URL}/fundos-imobiliarios/{ticker}",
        headers=PAGE_HEADERS,
    )
    response.raise_for_status()
    return response.text
