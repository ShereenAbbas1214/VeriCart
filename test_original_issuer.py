from web3 import Web3
import json
import time

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# Load contract
with open("contract_data.json", "r") as file:
    contract_data = json.load(file)

contract = w3.eth.contract(
    address=contract_data["address"],
    abi=contract_data["abi"]
)

# Accounts
admin = w3.eth.accounts[0]
account_2 = w3.eth.accounts[1]
original_issuer = w3.eth.accounts[2]

# Admin authorizes both issuers
for account in [account_2, original_issuer]:
    if not contract.functions.authorizedIssuers(account).call():
        tx = contract.functions.authorizeIssuer(
            account
        ).transact({"from": admin})
        w3.eth.wait_for_transaction_receipt(tx)

# Create a fresh certificate
certificate_id = f"VC-ORIGINAL-{int(time.time())}"

tx = contract.functions.issueCertificate(
    certificate_id,
    bytes.fromhex("c" * 64)
).transact({"from": original_issuer})

w3.eth.wait_for_transaction_receipt(tx)

print("Certificate issued by original issuer:", certificate_id)

# Try revoking it through another authorized issuer
try:
    tx = contract.functions.revokeCertificate(
        certificate_id
    ).transact({"from": account_2})

    w3.eth.wait_for_transaction_receipt(tx)

    print("FAILED: Another issuer revoked the certificate!")

except Exception as error:
    print("PASSED: Another authorized issuer cannot revoke this certificate.")
    print("Reason:", str(error))