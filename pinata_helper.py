import streamlit as st
import requests

# Get the API keys from the secure secrets file
PINATA_API_KEY = st.secrets["pinata"]["api_key"]
PINATA_API_SECRET = st.secrets["pinata"]["api_secret"]

PINATA_API_URL = "https://api.pinata.cloud/pinning/pinFileToIPFS"
# New URL for listing files
PINATA_DATA_URL = "https://api.pinata.cloud/data/pinList"

def upload_to_pinata(file_bytes, filename):
    """
    Uploads a file (in bytes) to Pinata IPFS.
    Returns the CID (IpfsHash) if successful, otherwise None.
    """
    headers = {
        "pinata_api_key": PINATA_API_KEY,
        "pinata_secret_api_key": PINATA_API_SECRET,
    }
    
    files = {
        'file': (filename, file_bytes)
    }

    try:
        response = requests.post(PINATA_API_URL, headers=headers, files=files, timeout=20)
        
        if response.status_code == 200:
            result = response.json()
            return result.get("IpfsHash")
        else:
            st.error(f"Pinata API Error: {response.status_code} - {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error to Pinata: {e}")
        return None

# --- NEW FUNCTION ---
def get_files_from_pinata():
    """
    Retrieves a list of all files pinned to your Pinata account.
    """
    headers = {
        "pinata_api_key": PINATA_API_KEY,
        "pinata_secret_api_key": PINATA_API_SECRET,
    }
    
    # We can add filters here, but for now, we'll get all files
    params = {
        "status": "pinned",
    }

    try:
        response = requests.get(PINATA_DATA_URL, headers=headers, params=params, timeout=20)
        
        if response.status_code == 200:
            result = response.json()
            return result.get("rows", [])
        else:
            st.error(f"Pinata API Error: {response.status_code} - {response.text}")
            return []
            
    except requests.exceptions.RequestException as e:
        st.error(f"Connection error to Pinata: {e}")
        return []




# import streamlit as st
# import requests

# # Get the API keys from the secure secrets file
# PINATA_API_KEY = st.secrets["pinata"]["api_key"]
# PINATA_API_SECRET = st.secrets["pinata"]["api_secret"]

# PINATA_API_URL = "https://api.pinata.cloud/pinning/pinFileToIPFS"

# def upload_to_pinata(file_bytes, filename):
#     """
#     Uploads a file (in bytes) to Pinata IPFS.
#     Returns the CID (IpfsHash) if successful, otherwise None.
#     """
#     headers = {
#         "pinata_api_key": PINATA_API_KEY,
#         "pinata_secret_api_key": PINATA_API_SECRET,
#     }
    
#     files = {
#         'file': (filename, file_bytes)
#     }

#     try:
#         response = requests.post(PINATA_API_URL, headers=headers, files=files, timeout=20)
        
#         # Check if the request was successful
#         if response.status_code == 200:
#             result = response.json()
#             return result.get("IpfsHash")
#         else:
#             st.error(f"Pinata API Error: {response.status_code} - {response.text}")
#             return None
            
#     except requests.exceptions.RequestException as e:
#         st.error(f"Connection error to Pinata: {e}")
#         return None
