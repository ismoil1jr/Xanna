import requests

PAYME_URL = "https://checkout.test.paycom.uz/api"
PAYME_ID = "YOUR_KASSA_ID"
PAYME_KEY = "YOUR_KASSA_PASSWORD"

HEADERS = {
    "Content-Type": "application/json",
    "X-Auth": f"{PAYME_ID}:{PAYME_KEY}"
}


def payme_request(payload: dict) -> dict:
    response = requests.post(
        PAYME_URL,
        json=payload,
        headers=HEADERS,
        timeout=30
    )
    response.raise_for_status()
    return response.json()


def create_subscription_receipt(phone: str) -> dict:
    payload = {
        "id": 1,
        "method": "receipts.create",
        "params": {
            "amount": 4_500_000,
            "account": {"phone": phone},
            "description": "Xanna AI – 3 oylik obuna",
            "detail": {
                "receipt_type": 0,
                "items": [
                    {
                        "title": "Xanna AI – 3 oylik obuna",
                        "price": 4_500_000,
                        "count": 1,
                        "code": "99999999999999999",
                        "vat_percent": 0,
                        "package_code": "SUBSCRIPTION"
                    }
                ]
            }
        }
    }
    return payme_request(payload)


def check_receipt(receipt_id: str) -> dict:
    payload = {
        "id": 2,
        "method": "receipts.check",
        "params": {
            "id": receipt_id
        }
    }
    return payme_request(payload)
