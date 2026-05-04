import hashlib
import base64
import secrets 
import webbrowser
import json 
import os 
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs 


CREDENTIALS_PATH = os.path.expanduser("~/.insighta_credentials.json")


def generate_pkce_pair():
    verifier = secrets.token_urlsafe(64)
    sha256_hash = hashlib.sha256(verifier.encode()).digest()
    challenge = base64.urlsafe_b64encode(sha256_hash).rstrip(b'=').decode('utf-8')
    return verifier, challenge

def save_credentials(data):
    os.makedirs(os.path.dirname(CREDENTIALS_PATH), exist_ok=True)
    with open(CREDENTIALS_PATH, "w") as f:
        json.dump(data, f)


def load_credentials():
    if os.path.exists(CREDENTIALS_PATH):
        with open(CREDENTIALS_PATH, "r") as f:
            return json.load(f)
    return None


# class CallbackHandler(BaseHTTPRequestHandler):
#     def do_GET(self):
#         query = parse_qs(urlparse(self.path).query)
#         if "code" in query:
#             self.server.auth_code = query["code"][0]
#             self.send_response(200)
#             self.end_headers()
#             self.wfile.write(b"Logins successful! You can close this window.")
#         else:
#             self.send_response(400)
#             self.end_headers()
#             self.wfile.write(b"Missing authorization code.")




class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Parse the URL sent back by your Railway backend
        query_params = parse_qs(urlparse(self.path).query)
        
        # Look for the tokens instead of the 'code'
        if "access_token" in query_params and "refresh_token" in query_params:
            self.server.access_token = query_params["access_token"][0]
            self.server.refresh_token = query_params["refresh_token"][0]
            
            # Send a success response to the browser
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h1>Login Successful!</h1><p>You can close this window.</p>")
            
            # This flag tells your main loop to stop waiting and save the tokens
            self.server.authenticated = True 
        else:
            self.send_response(400)
            self.wfile.write(b"Login failed: Tokens not found in redirect.")


# def start_local_server(port=8000):
#     server = HTTPServer(('localhost', port), CallbackHandler)
#     server.auth_code = None
#     return server

# In insighta/auth_utils.py

def start_local_server(port=8000):
    server = HTTPServer(('localhost', port), CallbackHandler)
    # Initialize these as None so the CLI knows what to look for
    server.access_token = None
    server.refresh_token = None
    server.authenticated = False
    return server