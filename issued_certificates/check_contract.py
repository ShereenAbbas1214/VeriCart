from web3 import Web3

w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

contract_address = "0x8B7f39524C961bC404D1EF750defEB170c41489a"

print("Connected:", w3.is_connected())
print("Chain ID:", w3.eth.chain_id)

code = w3.eth.get_code(
    Web3.to_checksum_address(contract_address)
)

print("Contract code length:", len(code))
print("Contract deployed:", len(code) > 0)