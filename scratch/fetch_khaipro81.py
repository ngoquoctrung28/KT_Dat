import requests
import json

url = "https://csbpnlintyiyskgdogoc.supabase.co/rest/v1/users"
key = "sb_secret_fgI-uUWdhiHzyLQiSvGaog_ij9gMmPe"
headers = {
    "apikey": key,
    "Authorization": f"Bearer {key}",
    "Content-Type": "application/json"
}

username = "Khaipro81"
try:
    target_url = f"{url}?username=eq.{username}&limit=1"
    response = requests.get(target_url, headers=headers, timeout=10)
    data = response.json()
    if data:
        user = data[0]
        # Avoid printing full record with Vietnamese characters to prevent encoding errors
        print(f"Username: {user.get('username')}")
        print(f"Password: {user.get('password')}")
        print(f"Role: {user.get('role')}")
    else:
        print("User not found.")
except Exception as e:
    print(f"Error: {e}")
