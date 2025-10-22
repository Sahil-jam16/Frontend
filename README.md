# 🛡️ Forensic Chain of Custody - Digital Evidence Management System

This project is a web-based application designed to manage the chain of custody for digital evidence using blockchain technology. It provides a secure, transparent, and immutable ledger for logging, tracking, and transferring evidence items, ensuring their integrity throughout an investigation.

The frontend is built with Streamlit, interacting with a local Ethereum blockchain (via Hardhat) and storing evidence files on the InterPlanetary File System (IPFS) through the Pinata pinning service.

 
*(Note: Replace with an actual screenshot of the application)*

---

## ✨ Core Features

- **Immutable Ledger**: Utilizes a blockchain smart contract to create a tamper-proof record of all evidence-related actions.
- **Decentralized File Storage**: Stores actual evidence files on IPFS, with the content identifier (CID) recorded on the blockchain. This decouples the proof from the data, enhancing security and availability.
- **User-Friendly Interface**: A clean, multi-page Streamlit application for easy interaction.
- **Evidence Logging**: Upload evidence files, which are pinned to IPFS, and log the metadata (Case ID, Item Name, File CID) to the blockchain.
- **Ownership & Transfer**: Each evidence item has a clear owner. The system allows for the secure transfer of custody from one investigator to another, with each transfer recorded as a transaction.
- **Complete History (Chain of Custody)**: View the full, timestamped history of any evidence item, from its creation to all subsequent transfers.
- **Personalized Dashboards**: Investigators can log in and view a dashboard of all evidence items currently under their custody.
- **Secure File Explorer**: A dedicated tab to view and access your files on IPFS, cross-referenced with blockchain ownership records to ensure you only see what you own.

---

## ⚙️ Tech Stack

- **Frontend**: Python with [Streamlit](https://streamlit.io/)
- **Blockchain Interaction**: [Web3.py](https://web3py.readthedocs.io/)
- **Local Blockchain**: [Hardhat](https://hardhat.org/) (for development and testing)
- **File Storage**: [IPFS](https://ipfs.tech/) via [Pinata](https://www.pinata.cloud/)
- **Dependencies**: `pandas`, `requests`

---

## 🚀 Getting Started

Follow these steps to set up and run the project on your local machine.

### 1. Prerequisites

Ensure you have the following installed:
- **Python 3.9+**: Download Python
- **Node.js and npm**: Required for Hardhat. Download Node.js
- **Git**: For cloning the repository.

### 2. Backend Setup (Blockchain)

This frontend requires a running instance of the `ChainOfCustody` smart contract.

1.  **Clone the Backend Repository** (Assuming it's in a separate directory):
    ```bash
    # Navigate to your main projects folder
    git clone <your-backend-repo-url>
    cd <your-backend-repo-folder>
    ```

2.  **Install Backend Dependencies**:
    ```bash
    npm install
    ```

3.  **Start the Local Hardhat Node**:
    This will start a local Ethereum node on `http://127.0.0.1:8545`. Keep this terminal window open.
    ```bash
    npx hardhat node
    ```

4.  **Deploy the Smart Contract**:
    Open a **new terminal** in the backend project folder and run the deployment script.
    ```bash
    npx hardhat run scripts/deploy.js --network localhost
    ```
    After deployment, the terminal will output the contract address. **Copy this address.**

    Example output:
    ```
    ChainOfCustody deployed to: 0x5FbDB2315678afecb367f032d93F642f64180aa3
    ```

### 3. Frontend Setup

1.  **Clone this Frontend Repository**:
    ```bash
    git clone <your-frontend-repo-url>
    cd Frontend
    ```

2.  **Update the Contract Address**:
    Open `blockchain_connector.py` and paste the contract address you copied from the backend deployment step into the `self.contract_address` variable.

    ```python
    # In blockchain_connector.py
    class BlockchainConnector:
        def __init__(self):
            # ...
            # --- 🔥 PASTE YOUR LATEST DEPLOYED CONTRACT ADDRESS HERE ---
            self.contract_address = "0x5FbDB2315678afecb367f032d93F642f64180aa3" 
            # ...
    ```

3.  **Update the ABI**:
    After deploying the contract, a new ABI file is generated in the backend artifacts directory (`<backend-folder>/artifacts/contracts/ChainOfCustody.sol/ChainOfCustody.json`). Copy the `abi` array from this JSON file and paste it into `Frontend/abi.json`, completely replacing its contents.

4.  **Create a Python Virtual Environment**:
    It's highly recommended to use a virtual environment.
    ```bash
    python -m venv CFVenv
    ```
    Activate it:
    - **Windows**: `CFVenv\Scripts\activate`
    - **macOS/Linux**: `source CFVenv/bin/activate`

5.  **Install Frontend Dependencies**:
    Create a `requirements.txt` file with the following content:
    ```txt
    streamlit
    pandas
    python-dotenv
    requests
    web3
    ```
    Then, install the packages:
    ```bash
    pip install -r requirements.txt
    ```

6.  **Set Up Secret Keys (Pinata)**:
    This project uses Pinata to store files on IPFS. You will need a free account and API keys.

    - Go to Pinata.cloud, sign up, and navigate to the "API Keys" section.
    - Create a new API key.

    - In the `Frontend` directory, create a file named `.streamlit/secrets.toml`.
    - Add your Pinata keys to this file like so:

      ```toml
      # .streamlit/secrets.toml

      [pinata]
      api_key = "YOUR_PINATA_API_KEY"
      api_secret = "YOUR_PINATA_API_SECRET"
      ```

### 4. Running the Application

With the Hardhat node running and the environment set up, you can now start the Streamlit application.

```bash
streamlit run app.py
```

Your web browser should open to the application's URL (usually `http://localhost:8501`). You can now log in as one of the demo users and begin interacting with the system.

---

## 🧪 Running the Backend Test

A Python script is included to perform an end-to-end test of the blockchain connector and smart contract functions. This is useful for verifying that your contract is deployed correctly and the connector can communicate with it.

Make sure your Hardhat node is running, then execute:
```bash
python test_connector.py
```
A successful run will print `--- ✅ FULL BACKEND TEST PASSED! ---`.

---

## 📂 Project Structure

```
Frontend/
├── .streamlit/
│   └── secrets.toml      # Securely stores API keys for Pinata (you must create this)
├── CFVenv/               # Python virtual environment (ignored by git)
├── abi.json              # Smart contract Application Binary Interface (ABI)
├── app.py                # The main Streamlit application file
├── blockchain_connector.py # Handles all communication with the Ethereum blockchain
├── pinata_helper.py      # Helper functions for uploading files to IPFS via Pinata
├── test_connector.py     # A script to test the backend connection and contract functions
├── requirements.txt      # List of Python dependencies (you should create this)
└── README.md             # This file
```

## 📖 How It Works

1.  **User Login**: The user selects a demo account. The application loads the corresponding Ethereum address and private key into the session state.
2.  **Logging Evidence (`➕ Log New Evidence` tab)**:
    - The user fills in a form with the Case ID, Item Name, and uploads the evidence file.
    - The file is sent to the `pinata_helper.py` module, which uploads it to IPFS via the Pinata API.
    - Pinata returns a unique Content Identifier (CID) for the file.
    - The `blockchain_connector.py` is called to execute the `logEvidence` function on the smart contract, passing the Case ID, Item Name, and the IPFS CID.
    - The transaction is signed with the user's private key and sent to the blockchain.
3.  **Viewing Evidence (`📊 My Evidence Dashboard` tab)**:
    - The app calls the `getEvidenceIdsByOwner` function on the contract, providing the logged-in user's address.
    - It iterates through the returned IDs and calls `getEvidenceDetails` for each one to populate the dashboard.
4.  **Transferring Evidence (`↔️ View & Transfer` tab)**:
    - The user fetches an evidence item by its ID. The app displays its details and full history by calling `getEvidenceDetails` and `getEvidenceHistory`.
    - If the logged-in user is the current owner, a transfer form is displayed.
    - Upon submission, the `transferEvidence` function is called on the contract, changing the `owner` of the evidence item to the new investigator's address. This action is permanently recorded on the blockchain.