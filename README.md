# VeriCart – Blockchain-Based Academic Certificate Verification System

## 1. Project Overview

VeriCart is a blockchain-based academic certificate verification system designed to help verify the authenticity of academic certificates and detect document tampering.

The system uses a Solidity smart contract deployed on a local Ethereum-compatible Ganache blockchain. A Flask web application provides the user interface for issuing, verifying, and revoking certificates.

## 2. Project Objectives

- Generate digital academic certificates in PDF format.
- Create a unique certificate ID for each certificate.
- Generate a SHA-256 hash of the certificate document.
- Store certificate verification records on the blockchain.
- Verify certificates by comparing document hashes.
- Detect modified or tampered PDF documents.
- Generate QR codes for certificate verification.
- Allow authorized issuers to issue certificates.
- Restrict certificate revocation to the original issuer.

## 3. Main Features

- **Certificate Issuance:** Generate academic certificates with unique IDs.
- **PDF Generation:** Create downloadable PDF certificates.
- **SHA-256 Hashing:** Generate a unique document hash.
- **QR Code:** Generate a QR code linked to the certificate verification page.
- **Certificate Verification:** Check certificate authenticity and document integrity.
- **Certificate Revocation:** Revoke certificates through the smart contract.
- **Blockchain Records:** Retrieve certificate records and their statuses.
- **Access Control:** Admin authorizes issuers, and only the original issuer can revoke their certificate.

## 4. Technologies Used

- Python
- Flask
- Solidity 0.8.20
- Web3.py
- Ganache
- SHA-256
- HTML and CSS
- QR Code
- ReportLab

## 5. Project Architecture

The project uses a Flask-based web application connected to a Solidity smart contract through Web3.py.

Certificate PDFs and related files are stored locally, while certificate IDs and document hashes are recorded on the blockchain.

## 6. Blockchain Configuration

- Network: Local Ganache development blockchain
- RPC URL: `http://127.0.0.1:7545`
- Chain ID: `1337`
- Network ID: `5777`

The application requires the local Ganache network to be running.

## 7. Installation and Setup

### Prerequisites

- Python installed
- Node.js installed
- Ganache installed
- PyCharm or another Python IDE

### Step 1: Install Dependencies

Open the project terminal and run:

```bash
pip install -r requirements.txt
```

### Step 2: Start Ganache

Open Ganache and start the Ethereum development workspace.

Make sure the RPC URL is:

```text
http://127.0.0.1:7545
```

### Step 3: Deploy the Smart Contract

If deploying a fresh contract, run:

```bash
python deploy.py
```

This creates or updates `contract_data.json` with the deployed contract address and ABI.

**Note:** If using the already deployed contract, keep the matching `contract_data.json` and Ganache workspace available. Do not redeploy unnecessarily.

### Step 4: Run the Flask Application

Run:

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## 8. Smart Contract Functions

- `authorizeIssuer(address issuer)` – Allows the admin to authorize an issuer.
- `issueCertificate(string certificateId, bytes32 documentHash)` – Issues a certificate.
- `verifyCertificate(string certificateId, bytes32 documentHash)` – Verifies certificate details and document hash.
- `revokeCertificate(string certificateId)` – Revokes a certificate, subject to issuer permissions.
- `getCertificateDetails(string certificateId)` – Retrieves certificate details.

## 9. Testing

The following test cases were performed:

- Unauthorized certificate issuance.
- Unauthorized certificate revocation.
- Duplicate certificate ID prevention.
- Admin-only issuer authorization.
- Authorized issuer certificate issuance.
- Original issuer-only revocation.
- Modified PDF detection.
- Invalid certificate ID handling.
- QR code verification using a mobile device.
- Empty PDF submission prevention.

## 10. Project Limitations

- The blockchain is a local Ganache development network, not a production blockchain.
- QR verification using the local IP address requires the mobile device and laptop to be connected to the same Wi-Fi network.
- Certificate PDFs and related student information are stored locally.
- The prototype uses synthetic demonstration data.

## 11. Privacy and Data

This project uses synthetic demonstration data. No real student personal information should be uploaded without proper authorization.

## 12. Future Enhancements

- Deployment on a production blockchain network.
- Secure authentication for different user roles.
- Cloud-based document storage.
- Publicly accessible certificate verification.
- Integration with university information systems.

## 13. Project Repository

GitHub repository link will be added after repository creation.