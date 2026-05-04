import requests 
from insighta.auth_utils import load_credentials, save_credentials 
from dotenv import load_dotenv
import os

load_dotenv()


BACKEND_URL = os.getenv("BACKEND_URL")


class APIClient:
    def __init__(self):
        self.base_url = BACKEND_URL


    def _get_headers(self):
        creds = load_credentials()
        headers = {"X-API-Version": "1"}
        if creds and "access_token" in creds:
            headers["Authorization"] = f"Bearer {creds['access_token']}"
        return headers
    

    def request(self, method, endpoint, **kwargs):
        url = f"{self.base_url}{endpoint}"
        headers = self._get_headers()
        if "headers" in kwargs:
            headers.update(kwargs.pop("headers"))
        response = requests.request(method, url, headers=headers, **kwargs)
        
        if response.status_code == 401:
            return requests.request(method, url, headers=self._get_headers(), **kwargs)
        return response
    

    def refresh_token(self):
        creds = load_credentials()
        if not creds or "refresh_token" not in creds:
            return False
        
        resp = requests.post(
            f"{self.base_url}/auth/refresh",
            json={"refresh_token": creds["refresh_token"]},
            headers={"X-API-Version": "1"}
        )
        if resp.status_code == 200:
            save_credentials(resp.json())
            return True
        return False