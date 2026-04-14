import os
import requests
import fnmatch
import sys

# Configuration
# Ensure these environment variables contain the Client ID and Secret 
# compatible with the id.cloud.ru OAuth method (as used in your working example).
CLIENT_ID = os.environ.get("CLOUDRU_KEY_ID")
CLIENT_SECRET = os.environ.get("CLOUDRU_SECRET")
# Project ID is often required for listing VMs in Evolution
PROJECT_ID = os.environ.get("CLOUDRU_PROJECT_ID") 

GIS_PROJECT_NAME = os.environ.get("GIS_PROJECT_NAME")
CLUSTER_NUMBER = os.environ.get("CLUSTER_NUMBER")

# Endpoints for Cloud.ru Evolution
AUTH_URL = "https://id.cloud.ru/auth/system/token"
COMPUTE_BASE_URL = "https://compute.api.cloud.ru/api/v1"

def get_token():
    print(f"Authenticating to {AUTH_URL}...")
    headers = {'Content-Type': 'application/x-www-form-urlencoded'}
    # Using client_credentials grant as seen in the working parent script
    data = {
        'grant_type': 'client_credentials',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
    }
    
    try:
        response = requests.post(AUTH_URL, data=data, headers=headers)
        response.raise_for_status()
        return response.json().get("access_token")
    except requests.exceptions.RequestException as e:
        print(f"Error getting token: {e}")
        if 'response' in locals() and response is not None:
             print(f"Response: {response.text}")
        sys.exit(1)

def get_instances(token):
    print("Listing instances...")
    url = f"{COMPUTE_BASE_URL}/vms"
    headers = {"Authorization": f"Bearer {token}"}
    
    # Filter by project_id if available, otherwise fetch all visible
    params = {}
    if PROJECT_ID:
        params['project_id'] = PROJECT_ID
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        # The Evolution API returns a dictionary with 'items' or a list
        # Based on the working script, it expects 'items'. 
        # API docs confirm: { "items": [ ... ], "total": ... }
        data = response.json()
        return data.get("items", [])
    except requests.exceptions.RequestException as e:
        print(f"Error listing instances: {e}")
        if 'response' in locals() and response is not None:
             print(f"Response: {response.text}")
        sys.exit(1)

def restart_instance(instance_id, instance_name, token):
    print(f"Restarting instance {instance_name} ({instance_id})...")
    # Correct Endpoint: /api/v1/vms/{id}/set-power
    url = f"{COMPUTE_BASE_URL}/vms/{instance_id}/set-power"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    # Correct Payload: state='reboot' is supported by Evolution API
    payload = {"state": "reboot"}
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        # 200 or 204 are typical success codes
        if response.status_code not in [200, 204]:
            print(f"Failed to restart {instance_name}. Status: {response.status_code}")
            print(f"Response: {response.text}")
        else:
            print(f"Successfully sent reboot command to {instance_name}")
    except requests.exceptions.RequestException as e:
        print(f"Error restarting instance {instance_name}: {e}")

def main():
    if not all([CLIENT_ID, CLIENT_SECRET, GIS_PROJECT_NAME, CLUSTER_NUMBER]):
        print("Missing required environment variables (CLOUDRU_KEY_ID, CLOUDRU_SECRET, GIS_PROJECT_NAME, CLUSTER_NUMBER).")
        sys.exit(1)

    token = get_token()
    instances = get_instances(token)
    
    pattern = f"kafka-broker-*-{GIS_PROJECT_NAME}-{CLUSTER_NUMBER}"
    print(f"Looking for VMs matching pattern: {pattern}")
    
    found = False
    for instance in instances:
        name = instance.get("name", "")
        if fnmatch.fnmatch(name, pattern):
            found = True
            restart_instance(instance.get("id"), name, token)
            
    if not found:
        print("No matching VMs found.")

if __name__ == "__main__":
    main()
