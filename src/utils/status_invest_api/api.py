import requests

BASE_URL = "https://statusinvest.com.br"

COMMON_HEADERS = {
    "accept": "*/*",
    "accept-language": "en-US,en;q=0.9,pt-BR;q=0.8,pt;q=0.7,es-MX;q=0.6,es;q=0.5",
    "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
    "x-requested-with": "XMLHttpRequest",
    "sec-ch-ua": '" Not;A Brand";v="99", "Google Chrome";v="97", "Chromium";v="97"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"macOS"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko)",
}

PAGE_HEADERS = {
    "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
    "accept-language": "en,en-US;q=0.9,pt-BR;q=0.8,pt;q=0.7,es-MX;q=0.6,es;q=0.5",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko)",
}

_ADVANCED_SEARCH_BASE = (
    BASE_URL
    + "/category/advancedsearchresult"
    "?search=%7B%22Sector%22%3A%22%22%2C%22SubSector%22%3A%22%22%2C%22Segment%22%3A%22%22%2C%22my_range%22%3A%220%3B25%22"
    "%2C%22dy%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22p_L%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22p_VP%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22p_Ativo%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22margemBruta%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22margemEbit%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22margemLiquida%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22p_Ebit%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22eV_Ebit%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22dividaLiquidaEbit%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22dividaliquidaPatrimonioLiquido%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22p_SR%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22p_CapitalGiro%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22p_AtivoCirculante%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22roe%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22roic%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22roa%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22liquidezCorrente%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22pl_Ativo%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22passivo_Ativo%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22giroAtivos%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22receitas_Cagr5%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22lucros_Cagr5%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22liquidezMediaDiaria%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%7D"
    "&CategoryType={category_type}"
)


def get_stocks_info() -> list[dict]:
    url = _ADVANCED_SEARCH_BASE.format(category_type=1)
    response = requests.get(url, headers=COMMON_HEADERS)
    response.raise_for_status()
    return response.json()


def get_stock_historical_info(ticker: str) -> dict | None:
    url = f"{BASE_URL}/acao/indicatorhistorical"
    response = requests.post(
        url,
        headers=COMMON_HEADERS,
        data=f"ticker={ticker}&time=5",
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("success"):
        return None
    return {item["key"]: item for item in data["data"]}


_TICKER_PRICE_HEADERS = {
    "accept": "*/*",
    "accept-language": "en-US,en;q=0.9,pt-BR;q=0.8,pt;q=0.7,es-MX;q=0.6,es;q=0.5",
    "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
    "x-requested-with": "XMLHttpRequest",
    "user-agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko)",
}


def get_stock_historical_price(ticker: str) -> list[dict] | None:
    url = f"{BASE_URL}/acao/tickerprice"
    response = requests.post(
        url,
        headers=_TICKER_PRICE_HEADERS,
        data=f"ticker={ticker}&type=4&currences%5B%5D=1",
    )
    response.raise_for_status()
    data = response.json()
    if not data or not data[0].get("prices"):
        return None
    return data[0]["prices"]


def get_stock_page_info(ticker: str) -> str:
    url = f"{BASE_URL}/acoes/{ticker}"
    response = requests.get(url, headers=PAGE_HEADERS)
    response.raise_for_status()
    return response.text


# ---------------------------------------------------------------------------
# Ações EUA
# ---------------------------------------------------------------------------

def get_eua_stocks_info() -> list[dict]:
    url = _ADVANCED_SEARCH_BASE.format(category_type=12)
    response = requests.get(url, headers=COMMON_HEADERS)
    response.raise_for_status()
    return response.json()


def get_eua_stock_historical_info(ticker: str) -> dict | None:
    url = f"{BASE_URL}/stock/indicatorhistoricallist"
    ticker_lower = ticker.lower()
    response = requests.post(
        url,
        headers=COMMON_HEADERS,
        data=f"codes%5B%5D={ticker_lower}&time=5&byQuarter=false&futureData=false",
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("success"):
        return None
    return {item["key"]: item for item in data["data"][ticker_lower]}


def get_eua_stock_historical_price(ticker: str) -> list[dict] | None:
    url = f"{BASE_URL}/stock/tickerprice"
    response = requests.post(
        url,
        headers=COMMON_HEADERS,
        data=f"ticker={ticker}&type=4&currences%5B%5D=2",
    )
    response.raise_for_status()
    data = response.json()
    if not data or not data[0].get("prices"):
        return None
    return data[0]["prices"]


def get_eua_stock_page_info(ticker: str) -> str:
    url = f"{BASE_URL}/acoes/eua/{ticker.lower()}"
    response = requests.get(url, headers=PAGE_HEADERS)
    response.raise_for_status()
    return response.text


# ---------------------------------------------------------------------------
# FIIs
# ---------------------------------------------------------------------------

_FII_ADVANCED_SEARCH_BASE = (
    BASE_URL
    + "/category/advancedsearchresult"
    "?search=%7B%22Sector%22%3A%22%22%2C%22SubSector%22%3A%22%22%2C%22Segment%22%3A%22%22%2C%22my_range%22%3A%220%3B25%22"
    "%2C%22dy%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22p_VP%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22p_Ativo%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22percentualAtivos%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22percentualCaixa%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22abatimentos%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22p_Caixa%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22valorPatrimonialCota%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22cVm%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22liquidezmediadiaria%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22numeroCotas%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%2C%22numeroFundos%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D"
    "%2C%22numeroAtivos%22%3A%7B%22Item1%22%3Anull%2C%22Item2%22%3Anull%7D%7D"
    "&CategoryType=2"
)


def get_fiis_info() -> list[dict]:
    response = requests.get(_FII_ADVANCED_SEARCH_BASE, headers=COMMON_HEADERS)
    response.raise_for_status()
    return response.json()


def get_fii_historical_info(ticker: str) -> dict | None:
    url = f"{BASE_URL}/fii/indicatorhistorical"
    response = requests.post(
        url,
        headers=COMMON_HEADERS,
        data=f"ticker={ticker}&time=5",
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("success"):
        return None
    return {item["key"]: item for item in data["data"]}


def get_fii_historical_price(ticker: str) -> list[dict] | None:
    url = f"{BASE_URL}/fii/tickerprice"
    response = requests.post(
        url,
        headers=COMMON_HEADERS,
        data=f"ticker={ticker}&type=4&currences%5B%5D=1",
    )
    response.raise_for_status()
    data = response.json()
    if not data or not data[0].get("prices"):
        return None
    return data[0]["prices"]


def get_fii_page_info(ticker: str) -> str:
    url = f"{BASE_URL}/fundos-imobiliarios/{ticker}"
    response = requests.get(url, headers=PAGE_HEADERS)
    response.raise_for_status()
    return response.text
