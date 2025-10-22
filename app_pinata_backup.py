import streamlit as st
import pandas as pd
from blockchain_connector import BlockchainConnector
from datetime import datetime
import time
from pinata_helper import upload_to_pinata

# --- 1. SET UP PAGE CONFIG AND HARDCODED ACCOUNTS ---

st.set_page_config(
    page_title="Forensic Chain of Custody",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEMO_ACCOUNTS = {
    "Admin / Lead Investigator": {
        "address": "0xf39fd6e51aad88f6f4ce6ab8827279cfffb92266",
        "key": "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
    },
    "Investigator Alice": {
        "address": "0x70997970c51812dc3a010c7d01b50e0d17dc79c8",
        "key": "0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d"
    },
    "Investigator Bob": {
        "address": "0x3c44cdddb6a900fa2b585dd299e03d12fa4293bc",
        "key": "0x5de4111afa1a4b94908f83103eb1f1706367c2e68ca870fc3fb9a804cdab365a"
    },
    "Forensics Specialist Charlie": {
        "address": "0x90f79bf6eb2c4f870365e785982e1f101e93b906",
        "key": "0x7c852118294e51e653712a81e05800f419141751be58f605c371e15141b007a6"
    }
}

# --- 2. SETUP BLOCKCHAIN CONNECTOR AND SESSION STATE ---

@st.cache_resource
def get_connector():
    try:
        return BlockchainConnector()
    except Exception as e:
        st.error(f"🚫 Failed to connect to blockchain: {e}")
        st.info("Please ensure your Hardhat node is running.")
        return None

connector = get_connector()

if connector is None:
    st.stop()

# Initialize session state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_address = ""
    st.session_state.private_key = ""
    st.session_state.user_name = ""

# --- !! NEW STATE VARIABLES FOR THE FIX !! ---
if "view_evidence_id" not in st.session_state:
    st.session_state.view_evidence_id = None
if "view_details" not in st.session_state:
    st.session_state.view_details = None
if "view_history" not in st.session_state:
    st.session_state.view_history = None


# --- 3. SIDEBAR FOR LOGIN (Unchanged) ---
with st.sidebar:
    st.image("https://img.icons8.com/external-flaticons-lineal-color-flat-icons/128/external-blockchain-banking-flaticons-lineal-color-flat-icons.png", width=80)
    st.title("Chain of Custody")

    if st.session_state.logged_in:
        st.success(f"Logged In As: **{st.session_state.user_name}**")
        st.code(st.session_state.user_address, language=None)
        if st.button("Logout", use_container_width=True, type="primary"):
            for key in st.session_state.keys():
                del st.session_state[key]
            st.rerun()
    else:
        st.header("👤 Investigator Login")
        selected_user = st.selectbox("Select a Demo User to Login", options=list(DEMO_ACCOUNTS.keys()))
        if st.button(f"Login as {selected_user}", use_container_width=True):
            user_data = DEMO_ACCOUNTS[selected_user]
            st.session_state.logged_in = True
            st.session_state.user_address = user_data["address"]
            st.session_state.private_key = user_data["key"]
            st.session_state.user_name = selected_user
            st.rerun()

# --- 4. MAIN APPLICATION (Tabs are unchanged) ---
if not st.session_state.logged_in:
    st.header("Welcome to the Digital Evidence Management System")
    st.info("Please log in using the sidebar to access the dashboard.")
    st.image("https://images.unsplash.com/photo-1639322537228-f710d846310a?q=80&w=1932", caption="Secure, verifiable, and immutable.")
else:
    tab_dashboard, tab_log, tab_transfer = st.tabs(["📊 My Evidence Dashboard", "➕ Log New Evidence", "↔️ View & Transfer"])

    # --- TAB 1: DASHBOARD (Unchanged) ---
    with tab_dashboard:
        st.header(f"📊 Evidence Dashboard for {st.session_state.user_name}")
        with st.spinner("Fetching your evidence from the blockchain..."):
            try:
                owned_ids = connector.get_evidence_ids_by_owner(st.session_state.user_address)
                if not owned_ids:
                    st.info("You do not currently own any evidence items.")
                else:
                    evidence_list = []
                    for eid in owned_ids:
                        details = connector.get_evidence_details(eid)
                        evidence_list.append({
                            "ID": details[0],
                            "Case ID": details[1],
                            "Item Name": details[2],
                            "File CID": details[3],
                            "Logged Date": datetime.fromtimestamp(details[4]).strftime('%Y-%m-%d %H:%M:%S')
                        })
                    df = pd.DataFrame(evidence_list)
                    st.dataframe(df, use_container_width=True, hide_index=True)
            except Exception as e:
                st.error(f"An error occurred while fetching your dashboard: {e}")

    # --- TAB 2: LOG NEW EVIDENCE (Unchanged) ---
    with tab_log:
        st.header("➕ Log a New Piece of Evidence")
        st.info("This form first uploads the evidence file to IPFS, then logs its unique hash to the immutable blockchain.")
        
        with st.form("log_evidence_form", clear_on_submit=True, border=False):
            case_id = st.text_input("Case ID", placeholder="e.g., CASE-2025-001")
            item_name = st.text_input("Evidence Item Name", placeholder="e.g., Laptop, SN: X1Y2Z3")
            
            # The new file uploader widget
            uploaded_file = st.file_uploader("Upload Evidence File", type=None)
            
            submit_button = st.form_submit_button("Upload File & Log to Blockchain", use_container_width=True, type="primary")
            
            if submit_button:
                if not all([case_id, item_name, uploaded_file]):
                    st.warning("Please fill out all fields and upload a file.")
                else:
                    # Step 1: Upload to IPFS
                    with st.spinner("Uploading evidence file to IPFS via Pinata..."):
                        file_bytes = uploaded_file.getvalue()
                        filename = uploaded_file.name
                        cid = upload_to_pinata(file_bytes, filename)
                    
                    if cid:
                        st.info(f"✅ File uploaded to IPFS. CID: `{cid}`")
                        
                        # Step 2: Log to Blockchain
                        with st.spinner("Submitting transaction to the blockchain..."):
                            receipt = connector.log_evidence(
                                case_id, 
                                item_name, 
                                cid, # Pass the real CID to the contract
                                st.session_state.private_key
                            )
                            if receipt:
                                st.success("Evidence successfully logged to the blockchain!")
                                st.balloons()
                            else:
                                st.error("Failed to log evidence to the blockchain.")
                    else:
                        st.error("Failed to upload file to IPFS. Blockchain transaction was not sent.")

    # --- !! TAB 3: VIEW & TRANSFER (COMPLETELY RE-WRITTEN) !! ---
    with tab_transfer:
        st.header("↔️ View Full History & Transfer Evidence")
        
        # 1. THE INPUTS
        # The key="view_id_input" is important
        evidence_id_input = st.number_input("Enter Evidence ID to View", min_value=0, step=1, key="view_id_input")
        
        if st.button("Fetch Full Details", use_container_width=True):
            # 2. THE FETCH BUTTON
            # Its *only* job is to save data to the session state.
            st.session_state.view_evidence_id = evidence_id_input
            st.session_state.view_details = None # Clear old data
            st.session_state.view_history = None # Clear old data
            try:
                with st.spinner("Fetching details..."):
                    st.session_state.view_details = connector.get_evidence_details(evidence_id_input)
                    st.session_state.view_history = connector.get_evidence_history(evidence_id_input)
            except Exception as e:
                st.error(f"Error fetching details: {e}")
                st.session_state.view_evidence_id = None # Reset on error

        # 3. THE DISPLAY AND FORM (DE-NESTED)
        # This code runs *outside* the "Fetch" button. It checks the session state.
        if st.session_state.view_details:
            try:
                details = st.session_state.view_details
                history = st.session_state.view_history
                item_id, item_case_id, item_name, item_cid, item_created, item_owner = details
                
                if item_owner == "0x0000000000000000000000000000000000000000":
                    st.error(f"No evidence found with ID {st.session_state.view_evidence_id}.")
                    st.session_state.view_evidence_id = None # Clear bad state
                else:
                    # --- Display Details ---
                    st.subheader(f"📜 Details for Evidence ID: {item_id}")
                    st.metric("Current Owner", f"{item_owner[:10]}...")
                    st.text_input("Case ID", item_case_id, disabled=True)
                    st.text_input("Item Name", item_name, disabled=True)
                    st.text_input("File CID", item_cid, disabled=True)
                    st.text_input("Creation Date", datetime.fromtimestamp(item_created).strftime('%Y-%m-%d %H:%M:%S'), disabled=True)
                    
                    st.subheader("⛓️ Chain of Custody")
                    history_df = pd.DataFrame([{
                        "Timestamp": datetime.fromtimestamp(e[0]).strftime('%Y-%m-%d %H:%M:%S'),
                        "Action": e[2],
                        "Investigator": e[1]
                    } for e in history])
                    st.dataframe(history_df, use_container_width=True, hide_index=True)
                    
                    st.divider()

                    # --- Transfer Section ---
                    if item_owner.lower() == st.session_state.user_address.lower():
                        with st.form("transfer_form"):
                            st.subheader("🔑 Transfer Ownership")
                            user_names = list(DEMO_ACCOUNTS.keys())
                            selected_user_name = st.selectbox("Transfer to", options=user_names)
                            
                            transfer_button = st.form_submit_button("Authorize & Transfer Ownership", use_container_width=True, type="primary")
                            
                            if transfer_button:
                                # This code now runs correctly!
                                with st.spinner("Submitting transfer transaction..."):
                                    try:
                                        new_owner_address = DEMO_ACCOUNTS[selected_user_name]["address"]
                                        
                                        # Get the ID from session state
                                        current_id_to_transfer = st.session_state.view_evidence_id 
                                        
                                        receipt = connector.transfer_evidence(
                                            current_id_to_transfer, 
                                            new_owner_address,
                                            st.session_state.private_key
                                        )
                                        if receipt:
                                            st.success("Transfer successful!")
                                            time.sleep(2)
                                            st.info("The dashboard and item view will update on the next fetch.")
                                            # Clear state after successful transfer
                                            st.session_state.view_evidence_id = None
                                            st.session_state.view_details = None
                                            st.session_state.view_history = None
                                            st.rerun() # Rerun to clear the display
                                        else:
                                            st.error("Transfer failed. Check the terminal for errors.")
                                    except Exception as e:
                                        st.error(f"An error occurred during transfer: {e}")
                    else:
                        st.warning("You are not the current owner of this evidence.")
            except Exception as e:
                st.error(f"An error occurred displaying details: {e}")
                st.session_state.view_evidence_id = None # Clear bad state