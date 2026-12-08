
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract CertificateRegistry {

    address public owner;

    mapping(address => bool) public authorizedIssuers;

    struct Certificate {
        string certificateId;
        bytes32 documentHash;
        address issuer;
        uint256 issueDate;
        bool revoked;
        bool exists;
    }

    mapping(string => Certificate) private certificates;

    event CertificateIssued(
        string certificateId,
        address issuer
    );

    event CertificateRevoked(
        string certificateId
    );

    constructor() {
        owner = msg.sender;
        authorizedIssuers[msg.sender] = true;
    }

    modifier onlyOwner() {
        require(msg.sender == owner, "Only admin allowed");
        _;
    }

    modifier onlyIssuer() {
        require(
            authorizedIssuers[msg.sender],
            "Not an authorized issuer"
        );
        _;
    }

    function authorizeIssuer(address issuer)
        public
        onlyOwner
    {
        authorizedIssuers[issuer] = true;
    }

    function issueCertificate(
        string memory certificateId,
        bytes32 documentHash
    ) public onlyIssuer {

        require(
            !certificates[certificateId].exists,
            "Certificate already exists"
        );

        certificates[certificateId] = Certificate(
            certificateId,
            documentHash,
            msg.sender,
            block.timestamp,
            false,
            true
        );

        emit CertificateIssued(
            certificateId,
            msg.sender
        );
    }

    function verifyCertificate(
        string memory certificateId,
        bytes32 documentHash
    )
        public
        view
        returns (
            bool hashMatches,
            bool isActive,
            address issuer,
            uint256 issueDate
        )
    {
        Certificate memory cert = certificates[certificateId];

        if (!cert.exists) {
            return (false, false, address(0), 0);
        }

        return (
            cert.documentHash == documentHash,
            !cert.revoked,
            cert.issuer,
            cert.issueDate
        );
    }

    function getCertificateDetails(
       string memory certificateId
    )
       public
       view
       returns (
         bytes32 documentHash,
         address issuer,
         uint256 issueDate,
         bool revoked,
         bool exists
       )
    {
      Certificate memory cert = certificates[certificateId];

      return (
           cert.documentHash,
           cert.issuer,
           cert.issueDate,
           cert.revoked,
           cert.exists
      );
     }

    function revokeCertificate(
        string memory certificateId
    ) public onlyIssuer {

        require(
            certificates[certificateId].exists,
            "Certificate not found"
        );

        require(
            certificates[certificateId].issuer == msg.sender,
            "Only original issuer can revoke"
        );

        certificates[certificateId].revoked = true;

        emit CertificateRevoked(certificateId);
    }
}
