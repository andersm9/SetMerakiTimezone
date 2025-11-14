import requests
import time

# Configuration
API_KEY = "your_api_key_here"
ORG_ID = "your_org_id_here"
TIMEZONE = "America/Los_Angeles"  # Change to your desired timezone

# API Base URL
BASE_URL = "https://api.meraki.com/api/v1"

# Headers
headers = {
    "X-Cisco-Meraki-API-Key": API_KEY,
    "Content-Type": "application/json"
}

def get_all_networks(org_id):
    """
    Retrieve all networks in an organization.
    Handles pagination automatically.
    """
    networks = []
    url = f"{BASE_URL}/organizations/{org_id}/networks"
    
    while url:
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            networks.extend(response.json())
            
            # Check for pagination link in headers
            link_header = response.headers.get('Link', '')
            if 'rel=next' in link_header:
                # Extract next URL from Link header
                next_link = [link.split(';')[0].strip('<> ') 
                           for link in link_header.split(',') 
                           if 'rel=next' in link]
                url = next_link[0] if next_link else None
            else:
                url = None
        else:
            print(f"Error retrieving networks: {response.status_code}")
            print(f"Response: {response.text}")
            break
            
        # Rate limiting - be nice to the API
        time.sleep(0.2)
    
    return networks

def update_network_timezone(network_id, timezone):
    """
    Update the timezone for a specific network.
    """
    url = f"{BASE_URL}/networks/{network_id}"
    payload = {
        "timeZone": timezone
    }
    
    response = requests.put(url, headers=headers, json=payload)
    
    return response

def main():
    print(f"Starting timezone update for organization: {ORG_ID}")
    print(f"Target timezone: {TIMEZONE}\n")
    
    # Get all networks
    print("Retrieving all networks...")
    networks = get_all_networks(ORG_ID)
    print(f"Found {len(networks)} networks\n")
    
    if not networks:
        print("No networks found or error occurred.")
        return
    
    # Update timezone for each network
    success_count = 0
    error_count = 0
    
    for network in networks:
        network_id = network['id']
        network_name = network['name']
        current_timezone = network.get('timeZone', 'Not set')
        
        print(f"Updating network: {network_name} (ID: {network_id})")
        print(f"  Current timezone: {current_timezone}")
        
        response = update_network_timezone(network_id, TIMEZONE)
        
        if response.status_code == 200:
            print(f"  ✓ Successfully updated to {TIMEZONE}")
            success_count += 1
        else:
            print(f"  ✗ Error: {response.status_code} - {response.text}")
            error_count += 1
        
        print()
        
        # Rate limiting
        time.sleep(0.2)
    
    # Summary
    print("=" * 50)
    print("Summary:")
    print(f"  Total networks: {len(networks)}")
    print(f"  Successfully updated: {success_count}")
    print(f"  Errors: {error_count}")
    print("=" * 50)

if __name__ == "__main__":
    main()