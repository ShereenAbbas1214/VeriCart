
import json
import os
import uuid
import hashlib
from datetime import datetime

from flask import Flask, render_template, request, send_from_directory
from web3 import Web3
import qrcode

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors


app = Flask(__name__)
app.secret_key = "vericart_secret_key"

# Connect to Ganache
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# Load smart contract
with open("contract_data.json", "r") as file:
    contract_data = json.load(file)

contract_address = Web3.to_checksum_address(contract_data["address"])
contract_abi = contract_data["abi"]

contract = w3.eth.contract(
    address=contract_address,
    abi=contract_abi
)

admin_account = w3.eth.accounts[0]
print("Admin Account:", admin_account)
print("Contract Address:", contract.address)
print("Connected:", w3.is_connected())
print("Chain ID:", w3.eth.chain_id)
print("Contract Code Length:", len(w3.eth.get_code(contract.address)))
# Certificate storage folder
os.makedirs("issued_certificates", exist_ok=True)


@app.route("/")
def home():
    return render_template("index.html")
@app.route("/issue", methods=["GET"])
def issue_page():
    return render_template("issue.html")

@app.route("/issue", methods=["POST"])
def issue_certificate():

    try:
        # Get form information
        student_name = request.form["student_name"].strip()
        student_id = request.form["student_id"].strip()
        degree = request.form["degree"].strip()
        institution = request.form["institution"].strip()
        graduation_year = request.form["graduation_year"].strip()

        if not all([student_name, student_id, degree,
                    institution, graduation_year]):
            return show_error(
              "Missing Information",
              "Please complete all certificate details before issuing a certificate."
)

        # Generate unique certificate ID
        certificate_id = "VC-" + uuid.uuid4().hex[:10].upper()

        # Create filenames
        filename = certificate_id + ".pdf"
        pdf_path = os.path.join("issued_certificates", filename)

        qr_path = os.path.join(
            "issued_certificates",
            certificate_id + "_QR.png"
        )

        # Generate QR code
        verification_url = f"http://192.168.1.20:5000/verify?certificate_id={certificate_id}"

        qr = qrcode.make(verification_url)
        qr.save(qr_path)

        # Create PDF certificate
        pdf = canvas.Canvas(pdf_path, pagesize=A4)
        width, height = A4

        pdf.setStrokeColor(colors.HexColor("#81529e"))
        pdf.setLineWidth(4)
        pdf.rect(35, 35, width - 70, height - 70)

        pdf.setFont("Helvetica-Bold", 26)
        pdf.setFillColor(colors.HexColor("#49345f"))
        pdf.drawCentredString(
            width / 2, height - 110, "VERICART"
        )

        pdf.setFont("Helvetica", 13)
        pdf.setFillColor(colors.black)
        pdf.drawCentredString(
            width / 2, height - 145,
            "ACADEMIC CERTIFICATE"
        )

        pdf.setFont("Helvetica", 14)
        pdf.drawCentredString(
            width / 2, height - 220,
            "This is to certify that"
        )

        pdf.setFont("Helvetica-Bold", 23)
        pdf.drawCentredString(
            width / 2, height - 265, student_name
        )

        pdf.setFont("Helvetica", 14)
        pdf.drawCentredString(
            width / 2, height - 310,
            "has successfully completed"
        )

        pdf.setFont("Helvetica-Bold", 18)
        pdf.drawCentredString(
            width / 2, height - 350, degree
        )

        pdf.setFont("Helvetica", 13)
        pdf.drawCentredString(
            width / 2, height - 395,
            institution
        )

        pdf.drawCentredString(
            width / 2, height - 425,
            "Graduation Year: " + graduation_year
        )

        pdf.setFont("Helvetica-Bold", 12)
        pdf.drawString(65, 130, "Certificate ID: " + certificate_id)

        pdf.setFont("Helvetica", 10)
        pdf.drawString(
            65, 105,
            "Issue Date: " + datetime.now().strftime("%d-%m-%Y")
        )

        # Add QR code to PDF
        pdf.drawImage(
            qr_path, width - 155, 65,
            width=85, height=85
        )

        pdf.save()

        # Calculate SHA-256 hash of PDF
        with open(pdf_path, "rb") as file:
            document_hash = hashlib.sha256(file.read()).hexdigest()

        # Store hash on blockchain
        tx_hash = contract.functions.issueCertificate(
            certificate_id,
            bytes.fromhex(document_hash)
        ).transact({
            "from": admin_account
        })

        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)


        return render_template(
            "result.html",
            title="Certificate Issued Successfully",
            message="Your academic certificate has been generated and registered on the blockchain.",
            status_icon="✓",
            status_color="#8DE0B5",
            status_bg="#23483D",
            section_title="Certificate Details",
            details=[
                {"label": "Student Name", "value": student_name},
                {"label": "Certificate ID", "value": certificate_id},
                {"label": "SHA-256 Document Hash", "value": document_hash, "full": True},
                {"label": "Blockchain Transaction", "value": tx_hash.hex(), "full": True},
                {"label": "Block Number", "value": str(receipt.blockNumber)}
            ],
            actions=[
                {"label": "Download Certificate PDF", "url": f"/download/{filename}"},
                {"label": "Back to Dashboard", "url": "/"}
            ]
        )



    except Exception as error:

        return show_error(

            "Certificate Issuance Failed",

            "We could not issue the certificate. Please check the application and blockchain connection, then try again."

        )


@app.route("/download/<filename>")
def download_certificate(filename):
    return send_from_directory(
        "issued_certificates",
        filename,
        as_attachment=True
    )

from html import escape

def show_error(title, message):
    return render_template(
        "result.html",
        title=title,
        message=message,
        status_icon="!",
        status_color="#ff7777",
        status_bg="#542d3b",
        section_title="Error Details",
        details=[],
        actions=[
            {"label": "Try Again", "url": request.referrer or "/"},
            {"label": "Back to Dashboard", "url": "/"}
        ]
    )

@app.route("/verify", methods=["GET"])
def verify_page():
    return render_template("verify.html")



@app.route("/verify", methods=["POST"])
def verify_certificate():

    try:
        certificate_id = request.form["certificate_id"].strip()
        uploaded_file = request.files.get("certificate")

        if not certificate_id:
            return show_error(
                "Certificate ID Required",
                "Please enter a certificate ID before verification."
            )

        if not uploaded_file or not uploaded_file.filename:
            return show_error(
                "PDF Required",
                "Please upload a PDF certificate to continue verification."
            )

        if not uploaded_file.filename.lower().endswith(".pdf"):
            return show_error(
                "Invalid File Type",
                "Only PDF files are allowed. Please upload a valid PDF certificate."
             )

        pdf_data = uploaded_file.read()

        if not pdf_data:
            return show_error(
                "Empty PDF",
                "The uploaded PDF file is empty. Please select a valid certificate."
            )

        document_hash = hashlib.sha256(pdf_data).hexdigest()

        hash_matches, is_active, issuer, issue_date = (
            contract.functions.verifyCertificate(
                certificate_id,
                bytes.fromhex(document_hash)
            ).call()
        )

        zero_address = "0x0000000000000000000000000000000000000000"

        # Determine result
        if issuer == zero_address:
            title = "Certificate Not Found"
            message = "This certificate does not exist on the blockchain."
            status_icon = "✕"
            status_color = "#ff7777"
            status_bg = "#542d3b"

        elif not is_active:
            title = "Certificate Revoked"
            message = "This certificate has been revoked and is no longer valid."
            status_icon = "⊘"
            status_color = "#ff7777"
            status_bg = "#542d3b"

        elif not hash_matches:
            title = "Certificate Modified or Invalid"
            message = "The uploaded PDF does not match the original blockchain record."
            status_icon = "!"
            status_color = "#ff7777"
            status_bg = "#542d3b"

        else:
            title = "Certificate Valid"
            message = "The uploaded certificate successfully matches the blockchain record."
            status_icon = "✓"
            status_color = "#8DE0B5"
            status_bg = "#23483D"

        issue_date_display = (
            datetime.fromtimestamp(issue_date).strftime("%d-%m-%Y")
            if issue_date else "Not available"
        )

        return render_template(
            "result.html",
            title=title,
            message=message,
            status_icon=status_icon,
            status_color=status_color,
            status_bg=status_bg,
            section_title="Verification Details",
            details=[
                {"label": "Certificate ID", "value": certificate_id},
                {"label": "Blockchain Issuer", "value": issuer, "full": True},
                {"label": "Issue Date", "value": issue_date_display},
                {"label": "Uploaded PDF SHA-256", "value": document_hash, "full": True}
            ],
            actions=[
                {"label": "Verify Another Certificate", "url": "/verify"},
                {"label": "Back to Dashboard", "url": "/"}
            ]
        )

    except Exception as error:
        return f"Verification failed: {escape(str(error))}"



@app.route("/revoke", methods=["GET"])
def revoke_page():
    return render_template("revoke.html")


@app.route("/revoke", methods=["POST"])
def revoke_certificate():

    try:
        certificate_id = request.form["certificate_id"].strip()

        if not certificate_id:
            return show_error(
                "Certificate ID Required",
                "Please enter a certificate ID before revoking a certificate."
            )
        print("Contract Code Length:", len(w3.eth.get_code(contract.address)))
        # Check whether certificate exists
        hash_matches, is_active, issuer, issue_date = (
            contract.functions.verifyCertificate(
                certificate_id,
                bytes(32)
            ).call()

        )

        print("Certificate Issuer:", issuer)
        print("Current Admin Account:", admin_account)
        print("Same Account:", issuer.lower() == admin_account.lower())
        zero_address = "0x0000000000000000000000000000000000000000"

        if issuer == zero_address:
            return show_error(
                "Certificate Not Found",
                "This certificate does not exist on the blockchain, so it cannot be revoked."
            )

        if not is_active:
            return show_error(
                "Certificate Already Revoked",
                "This certificate has already been revoked and cannot be revoked again."
            )

        # Revoke certificate on blockchain
        tx_hash = contract.functions.revokeCertificate(
            certificate_id
        ).transact({
            "from": admin_account
        })

        receipt = w3.eth.wait_for_transaction_receipt(tx_hash)


        return render_template(
            "result.html",
            title="Certificate Revoked Successfully",
            message="This certificate has been successfully revoked on the blockchain and is no longer active.",
            status_icon="⊘",
            status_color="#ff7777",
            status_bg="#542d3b",
            section_title="Revocation Details",
            details=[
                {"label": "Certificate ID", "value": certificate_id},
                {"label": "Blockchain Transaction", "value": tx_hash.hex(), "full": True},
                {"label": "Block Number", "value": str(receipt.blockNumber)},
                {"label": "Certificate Status", "value": "Revoked"}
            ],
            actions=[
                {"label": "Check Blockchain Records", "url": "/records"},
                {"label": "Back to Dashboard", "url": "/"}
            ]
        )



    except Exception as error:

        app.logger.exception("Certificate revocation failed")

        return f"Revocation failed: {escape(str(error))}"
@app.route("/records", methods=["GET"])
def records_page():
    return render_template("records.html")

@app.route("/records", methods=["POST"])
def view_records():

    try:
        certificate_id = request.form["certificate_id"].strip()
        document_hash, issuer, issue_timestamp, revoked, exists = (
            contract.functions.getCertificateDetails(
                certificate_id
            ).call()
        )

        if not exists:
            return show_error(
                "Certificate Not Found",
                "No blockchain record exists for the entered certificate ID."
            )

        hash_display = "0x" + document_hash.hex()

        status = "Revoked" if revoked else "Active"

        formatted_date = datetime.fromtimestamp(
            int(issue_timestamp)
        ).strftime("%d-%m-%Y %I:%M:%S %p")

        zero_address = "0x0000000000000000000000000000000000000000"

        if issuer == zero_address:
            return "Certificate not found on blockchain."



        return render_template(
            "result.html",
            title="Blockchain Record Retrieved",
            message="Certificate information has been successfully retrieved from the blockchain.",
            status_icon="✓",
            status_color="#8DE0B5",
            status_bg="#23483D",
            section_title="Blockchain Certificate Details",
            details=[
                {"label": "Certificate ID", "value": certificate_id},
                {"label": "Issuer Address", "value": issuer, "full": True},
                {"label": "Issue Date", "value": formatted_date},
                {"label": "Document Hash (SHA-256)", "value": hash_display, "full": True},
                {"label": "Blockchain Status", "value": status}
            ],
            actions=[
                {"label": "Check Another Record", "url": "/records"},
                {"label": "Back to Dashboard", "url": "/"}
            ]
        )


    except Exception as error:

        return show_error(

            "Record Retrieval Failed",

            "We could not retrieve the blockchain record. Please check your connection and try again."

        )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
