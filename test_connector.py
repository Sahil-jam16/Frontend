from blockchain_connector import BlockchainConnector

def run_test():
    print("--- Starting Backend Test (v2) ---")
    
    try:
        connector = BlockchainConnector()
    except Exception as e:
        print(f"❌ TEST FAILED: Could not initialize connector: {e}")
        return

    # 1. Setup Accounts
    print("\n1. Setting up accounts...")
    investigator_A = {
        "address": "0xf39fd6e51aad88f6f4ce6ab8827279cfffb92266",
        "private_key": "0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80"
    }
    investigator_B = {
        "address": "0x70997970C51812dc3A010C7d01b50e0d17dc79C8",
        "private_key": "0x59c6995e998f97a5a0044966f0945389b4e6a41e9134ac0b7c7e8417Afb50b15"
    }
    print(f"  > Investigator A (Owner): {investigator_A['address']}")
    print(f"  > Investigator B (Recipient): {investigator_B['address']}")
    
    # 2. Log new evidence as Investigator A
    print("\n2. Logging new evidence as Investigator A...")
    case_id = "CASE-001"
    item_name = "Laptop SN: X1Y2Z3"
    file_cid = "QmXyZ...A1B2C3"
    
    # --- UPDATED CALL ---
    # Now passing 3 arguments
    receipt = connector.log_evidence(case_id, item_name, file_cid, investigator_A['private_key'])
    
    if receipt:
        print("  > ✅ Evidence logged successfully (ID: 0).")
        evidence_id = 0 
    else:
        print("  > ❌ TEST FAILED: Could not log evidence.")
        return

    # 3. Get details of the new evidence
    print(f"\n3. Retrieving details for Evidence ID {evidence_id}...")
    try:
        # --- UPDATED DETAILS ---
        # Now returns 6 values
        details = connector.get_evidence_details(evidence_id)
        # details = (id, caseId, itemName, fileCID, creationTimestamp, owner)
        print(f"  > ID: {details[0]}")
        print(f"  > Case: {details[1]}")
        print(f"  > Item Name: {details[2]}")
        print(f"  > File CID: {details[3]}")
        print(f"  > Owner: {details[5]}")
        
        assert details[5].lower() == investigator_A['address'].lower()
        print("  > ✅ Owner is correctly Investigator A.")
    except Exception as e:
        print(f"  > ❌ TEST FAILED: Could not get details: {e}")
        return

    # 4. Transfer evidence from A to B
    print(f"\n4. Transferring Evidence ID {evidence_id} from A to B...")
    transfer_receipt = connector.transfer_evidence(
        evidence_id, 
        investigator_B['address'], 
        investigator_A['private_key']
    )
    if transfer_receipt:
        print("  > ✅ Evidence transferred successfully.")
    else:
        print("  > ❌ TEST FAILED: Could not transfer evidence.")
        return

    # 5. Verify new owner is B
    print(f"\n5. Verifying new owner...")
    try:
        details = connector.get_evidence_details(evidence_id)
        print(f"  > Current Owner: {details[5]}")
        assert details[5].lower() == investigator_B['address'].lower()
        print("  > ✅ Owner is now correctly Investigator B.")
    except Exception as e:
        print(f"  > ❌ TEST FAILED: Could not verify new owner: {e}")
        return

    # 6. --- NEW TEST ---
    # Test the dashboard function
    print(f"\n6. Testing 'getEvidenceIdsByOwner' for Investigator B...")
    try:
        owner_ids = connector.get_evidence_ids_by_owner(investigator_B['address'])
        print(f"  > Found {len(owner_ids)} evidence item(s) for B.")
        assert len(owner_ids) == 1
        assert owner_ids[0] == evidence_id
        print(f"  > ✅ Correctly found [ID: {owner_ids[0]}].")
    except Exception as e:
        print(f"  > ❌ TEST FAILED: Could not get items by owner: {e}")
        return

    print("\n--- ✅ FULL BACKEND TEST PASSED! ---")

if __name__ == "__main__":
    run_test()