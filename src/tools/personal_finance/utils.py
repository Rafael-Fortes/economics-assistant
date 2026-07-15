import requests
from ...config.constants import ECONOMICS_ASSISTANT_MANAGER_BASE_URL


def manager_request(route: str, method: str, data: dict) -> dict:
    """
    Makes a request to the manager API
    """
    try:
        print(f"Making request to {ECONOMICS_ASSISTANT_MANAGER_BASE_URL}/{route}")
        url = f"{ECONOMICS_ASSISTANT_MANAGER_BASE_URL}/{route}"
        response = requests.request(method, url, json=data)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error making request to {url}: {e}")
        raise ValueError(f"Error making request to {url}: {e}")