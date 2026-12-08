
import json
from web3 import Web3
from solcx import compile_source, install_solc

# 1. Connect to Ganache
ganache_url = "http://127.0.0.1:7545"

w3 = Web3(Web3.HTTPProvider(ganache_url))

if not w3.is_connected():
    print("Ganache connection failed!")
    raise SystemExit

print("Connected to Ganache successfully!")

# 2. Get first Ganache account
account = w3.eth.accounts[0]

print("Deployment Account:", account)

# 3. Install Solidity compiler
print("Installing Solidity compiler...")

install_solc("0.8.20")

# 4. Read smart contract
with open("contracts/CertificateRegistry.sol", "r") as file:
    source_code = file.read()

# 5. Compile smart contract
print("Compiling smart contract...")

compiled = compile_source(
    source_code,
    output_values=["abi", "bin"],
    solc_version="0.8.20",
    evm_version="paris"
)

contract_id, contract_interface = compiled.popitem()

abi = contract_interface["abi"]
bytecode = contract_interface["bin"]

print("Smart contract compiled successfully!")

# 6. Create contract
CertificateRegistry = w3.eth.contract(
    abi=abi,
    bytecode=bytecode
)

# 7. Deploy on Ganache
print("Deploying contract to blockchain...")

tx_hash = CertificateRegistry.constructor().transact({
    "from": account
})

tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

contract_address = tx_receipt.contractAddress

# 8. Save contract information
contract_data = {
    "address": contract_address,
    "abi": abi
}

with open("contract_data.json", "w") as file:
    json.dump(contract_data, file, indent=4)

print("\n================================")
print("SMART CONTRACT DEPLOYED!")
print("================================")

print("Contract Address:", contract_address)
print("Transaction Hash:", tx_hash.hex())
print("Block Number:", tx_receipt.blockNumber)
print("Gas Used:", tx_receipt.gasUsed)

print("\nContract information saved successfully!")
