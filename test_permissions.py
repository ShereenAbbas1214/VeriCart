from web3 import Web3
import json

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# Load deployed contract
with open("contract_data.json", "r") as file:
    contract_data = json.load(file)

contract = w3.eth.contract(
    address=contract_data["address"],
    abi=contract_data["abi"]
)

# Get Ganache accounts
accounts = w3.eth.accounts

admin_account = accounts[0]
unauthorized_account = accounts[1]

print("Admin:", admin_account)
print("Unauthorized Account:", unauthorized_account)

# Test unauthorized certificate issuance
try:
    tx = contract.functions.issueCertificate(
        "TEST-UNAUTHORIZED-001",
        bytes.fromhex("a" * 64)
    ).transact({"from": unauthorized_account})

    w3.eth.wait_for_transaction_receipt(tx)
    print("FAILED: Unauthorized account issued certificate!")

except Exception as error:
    print("PASSED: Unauthorized account cannot issue certificates.")
    print("Reason:", str(error))
# Test unauthorized certificate revocation
try:
    tx = contract.functions.revokeCertificate(
        "VC-F815963F1D"
    ).transact({
        "from": unauthorized_account
    })

    w3.eth.wait_for_transaction_receipt(tx)
    print("FAILED: Unauthorized account revoked certificate!")

except Exception as error:
    print("PASSED: Unauthorized account cannot revoke another issuer's certificate.")
    print("Reason:", str(error))
# Test duplicate certificate ID
try:
    tx = contract.functions.issueCertificate(
        "VC-F815963F1D",
        bytes.fromhex("a" * 64)
    ).transact({
        "from": admin_account
    })

    w3.eth.wait_for_transaction_receipt(tx)
    print("FAILED: Duplicate certificate was accepted!")

except Exception as error:
    print("PASSED: Duplicate certificate ID rejected.")
    print("Reason:", str(error))
# Test unauthorized issuer authorization
try:
    new_issuer = accounts[2]

    tx = contract.functions.authorizeIssuer(
        new_issuer
    ).transact({
        "from": unauthorized_account
    })

    w3.eth.wait_for_transaction_receipt(tx)

    print("FAILED: Unauthorized account authorized a new issuer!")

except Exception as error:
    print("PASSED: Only contract owner can authorize issuers.")
    print("Reason:", str(error))
# Test authorized issuer functionality
new_issuer = accounts[2]

try:
    # Admin authorizes Account 3
    tx = contract.functions.authorizeIssuer(
        new_issuer
    ).transact({"from": admin_account})

    w3.eth.wait_for_transaction_receipt(tx)

    # Check authorization
    is_authorized = contract.functions.authorizedIssuers(
        new_issuer
    ).call()

    print("New issuer authorized:", is_authorized)

except Exception as error:
    print("FAILED:", str(error))
# Test certificate issuance by newly authorized issuer
try:
    tx = contract.functions.issueCertificate(
        "VC-AUTH-TEST-001",
        bytes.fromhex("b" * 64)
    ).transact({
        "from": new_issuer
    })

    receipt = w3.eth.wait_for_transaction_receipt(tx)

    print("PASSED: Authorized issuer can issue certificates.")
    print("Transaction status:", receipt.status)

except Exception as error:
    print("FAILED:", str(error))
# Test original issuer revocation
try:
    tx = contract.functions.revokeCertificate(
        "VC-AUTH-TEST-001"
    ).transact({
        "from": new_issuer
    })

    receipt = w3.eth.wait_for_transaction_receipt(tx)

    print("PASSED: Original issuer can revoke own certificate.")
    print("Transaction status:", receipt.status)

except Exception as error:
    print("FAILED:", str(error))