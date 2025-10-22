import json
from web3 import Web3
import os # Added for safety


# ChainOfCustodyModule#ChainOfCustody - 0x5FbDB2315678afecb367f032d93F642f64180aa3

'''
Account #0:  0xf39fd6e51aad88f6f4ce6ab8827279cfffb92266 (10000 ETH)
Private Key: 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80

Account #1:  0x70997970c51812dc3a010c7d01b50e0d17dc79c8 (10000 ETH)
Private Key: 0x59c6995e998f97a5a0044966f0945389dc9e86dae88c7a8412f4603b6b78690d
'''


import json
from web3 import Web3
import os

class BlockchainConnector:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider('http://127.0.0.1:8545'))
        if not self.w3.is_connected():
            raise Exception("Failed to connect to Hardhat node at http://127.0.0.1:8545")

        # --- 🔥 PASTE YOUR LATEST DEPLOYED CONTRACT ADDRESS HERE ---
        self.contract_address = "0x5FbDB2315678afecb367f032d93F642f64180aa3" 
        
        self.abi = self._load_abi()
        self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.abi)
        print("✅ BlockchainConnector initialized and connected to contract.")

    def _load_abi(self):
        script_dir = os.path.dirname(__file__)
        abi_path = os.path.join(script_dir, 'abi.json')
        try:
            with open(abi_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            raise Exception(f"abi.json not found. Looked in: {abi_path}")

    def create_account(self):
        account = self.w3.eth.account.create()
        return {
            "address": account.address,
            "private_key": account.key.hex()
        }

    def _get_default_gas_options(self, from_address):
        return {
            'from': from_address,
            'nonce': self.w3.eth.get_transaction_count(from_address),
            'gas': 2000000,
            'gasPrice': self.w3.eth.gas_price
        }

    # --- UPDATED FUNCTION ---
    # Now takes 3 arguments to pass to the contract
    def log_evidence(self, case_id, item_name, file_cid, private_key):
        """Logs a new piece of evidence to the blockchain."""
        try:
            account = self.w3.eth.account.from_key(private_key)
            address = account.address
            
            # Build the transaction with all 3 arguments
            tx = self.contract.functions.logEvidence(
                case_id,
                item_name,
                file_cid
            ).build_transaction(self._get_default_gas_options(address))
            
            signed_tx = self.w3.eth.account.sign_transaction(tx, private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return tx_receipt
        except Exception as e:
            print(f"Error in log_evidence: {e}")
            return None

    def transfer_evidence(self, evidence_id, new_owner_address, private_key):
        """Transfers an evidence item to a new owner."""
        try:
            checksum_new_owner = self.w3.to_checksum_address(new_owner_address)
            
            account = self.w3.eth.account.from_key(private_key)
            address = account.address
            
            tx = self.contract.functions.transferEvidence(
                evidence_id,
                checksum_new_owner
            ).build_transaction(self._get_default_gas_options(address))
            
            signed_tx = self.w3.eth.account.sign_transaction(tx, private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
            tx_receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)
            return tx_receipt
        except Exception as e:
            print(f"Error in transfer_evidence: {e}")
            return None

    def get_evidence_details(self, evidence_id):
        """Retrieves the core details of an evidence item."""
        return self.contract.functions.getEvidenceDetails(evidence_id).call()

    def get_evidence_history(self, evidence_id):
        """Retrieves the full history for a given piece of evidence."""
        return self.contract.functions.getEvidenceHistory(evidence_id).call()

    # --- THIS IS THE CORRECTED FUNCTION ---
    def get_evidence_ids_by_owner(self, owner_address):
        """Retrieves all evidence IDs for a specific owner."""
        try:
            # It correctly calls 'getEvidenceIdsByOwner', not 'evidenceCounter'
            checksum_owner = self.w3.to_checksum_address(owner_address)
            return self.contract.functions.getEvidenceIdsByOwner(checksum_owner).call()
        except Exception as e:
            print(f"Error in get_evidence_ids_by_owner: {e}")
            return []