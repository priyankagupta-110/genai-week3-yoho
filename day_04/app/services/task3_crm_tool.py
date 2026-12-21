import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from app.config import settings

def _get_retry_session() -> requests.Session:
    session = requests.Session()
    retries = Retry(
        total=3,
        backoff_factor=0.3,
        status_forcelist=[500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    return session

def get_customer_details(customer_id: int) -> dict:
    """Fetch customer profile details (name, plan, email, city) from the CRM system by customer ID."""
    url = f"{settings.CRM_API_URL}/customers/{customer_id}"
    session = _get_retry_session()
    try:
        response = session.get(url, timeout=5)
        if response.status_code == 404:
            return {"error": f"Customer with ID {customer_id} was not found in the CRM."}
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        return {"error": "The CRM service timed out. Please try again later."}
    except requests.exceptions.RequestException as exc:
        return {"error": f"Failed to reach CRM service: {str(exc)}"}
