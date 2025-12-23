import requests
from config import ETHERSCAN_API_KEY

BASE_URL = "https://api.etherscan.io/v2/api"
CHAIN_ID = 1  # Ethereum Mainnet

def get_transactions(address: str, limit: int = 5):
    params = {
        "chainid": CHAIN_ID,
        "module": "account",
        "action": "txlist",
        "address": address,
        "startblock": 0,
        "endblock": 99999999,
        "sort": "desc",
        "apikey": ETHERSCAN_API_KEY
    }

    response = requests.get(BASE_URL, params=params)
    data = response.json()

    print("ETHERSCAN V2 RESPONSE:", data)

    if not isinstance(data.get("result"), list):
        return {
            "error": data.get("message", "Unknown error"),
            "result": []
        }

    return {
        "error": None,
        "result": data["result"][:limit]
    }

def get_token_transactions(address: str, limit: int = 5):
    params = {
        "chainid": CHAIN_ID,
        "module": "account",
        "action": "tokentx",
        "address": address,
        "startblock": 0,
        "endblock": 99999999,
        "sort": "desc",
        "apikey": ETHERSCAN_API_KEY
    }

    response = requests.get(BASE_URL, params=params)
    data = response.json()

    if not isinstance(data.get("result"), list):
        return {
            "error": data.get("message"),
            "result": []
        }

    return {
        "error": None,
        "result": data["result"][:limit]
    }
