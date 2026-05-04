import argparse
import webbrowser
import dotenv
from rich.console import Console
from rich.table import Table
from insighta.auth_utils import generate_pkce_pair, start_local_server, save_credentials
from insighta.api_client import APIClient
from dotenv import load_dotenv
import os 

load_dotenv()


console = Console()
client = APIClient()



def handle_login(args):
    server = start_local_server()
    
    auth_url = (
        f"https://github.com/login/oauth/authorize?client_id={os.getenv('CLIENT_ID')}"
        f"&scope=user:email&state=cli" 
        f"&redirect_uri={os.getenv('BACKEND_URL')}/auth/github/callback"
    )
    
    console.print(f"[bold blue]Opening browser for GitHub login...")
    webbrowser.open(auth_url)
    
    # Waits for the redirect from Railway back to localhost.
    server.handle_request()
    
    # Check the server object for the tokens saved by CallbackHandler
    if hasattr(server, "access_token") and server.access_token:
        credentials = {
            "access_token": server.access_token,
            "refresh_token": server.refresh_token,
            "token_type": "bearer"
        }
        save_credentials(credentials) 
        console.print("[bold green]Successfully logged in!")
    else:
        console.print("[bold red]Login failed: Tokens not received.")



def handle_profiles_list(args):
    with console.status("[bold green]Fetching profiles..."):
        # Build query parameters based on CLI arguments
        params = {
            "page": args.page,
            "limit": args.limit
        }
        if args.gender: params["gender"] = args.gender
        if args.country: params["country"] = args.country
        
        # Request to the backend
        resp = client.request("GET", "/api/profiles/", params=params)
        
        if resp.status_code == 200:
            response_json = resp.json()
            profiles = response_json.get("data", [])
            total_count = response_json.get("total", 0)
            current_page = response_json.get("page", 1)
            total_pages = response_json.get("total_pages", 1)
            
            # Create the UI Table
            table = Table(
                title="Performance Profiles", 
                caption=f"Page {current_page} of {total_pages} (Total Profiles: {total_count})"
            )
            table.add_column("ID", style="cyan")
            table.add_column("Name", style="magenta")
            table.add_column("Country")
            table.add_column("Age")

            for p in profiles:
                table.add_row(
                    str(p.get('id', 'N/A')), 
                    p.get('name', 'N/A'), 
                    p.get('country_id', 'N/A'),
                    str(p.get('age', 'N/A'))
                )
            console.print(table)
        else:
            console.print(f"[bold red]Failed to fetch profiles. Error: {resp.status_code}")



def handle_profiles_search(args):
    with console.status("[bold green]Searching profiles..."):
        # Use the search endpoint with the 'q' parameter as defined in your backend
        resp = client.request("GET", "/api/profiles/search/", params={"q": args.query})
        
        if resp.status_code == 200:
            response_json = resp.json()
            profiles = response_json.get("data", [])
            
            if not profiles:
                console.print("[yellow]No profiles matched your search.")
                return

            table = Table(title=f"Search Results for: {args.query}")
            table.add_column("ID", style="cyan")
            table.add_column("Name", style="magenta")
            table.add_column("Gender")
            table.add_column("Country")

            for p in profiles:
                table.add_row(
                    str(p.get('id', 'N/A')), 
                    p.get('name', 'N/A'), 
                    p.get('gender', 'N/A'),
                    p.get('country_id', 'N/A')
                )
            console.print(table)
        else:
            console.print(f"[bold red]Search failed. Error: {resp.status_code}")




def main():
    parser = argparse.ArgumentParser(prog="insighta")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("login")
    
    profile_parser = subparsers.add_parser("profiles")
    p_sub = profile_parser.add_subparsers(dest="subcommand")
    
    list_cmd = p_sub.add_parser("list")
    list_cmd.add_argument("--gender", help="Filter by gender")
    list_cmd.add_argument("--country", help="Filter by country ID")

    list_cmd.add_argument("--page", type=int, default=1, help="Page number to retrieve")
    list_cmd.add_argument("--limit", type=int, default=10, help="Number of profiles per page (max 50)")

    search_parser = p_sub.add_parser("search")
    search_parser.add_argument("query", help="Natural language search query")

    args = parser.parse_args()

    if args.command == "login":
        handle_login(args)
    elif args.command == "profiles":
        if args.subcommand == "list":
            handle_profiles_list(args)
        elif args.subcommand == "search":
            handle_profiles_search(args)
        else:
            parser.print_help()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()