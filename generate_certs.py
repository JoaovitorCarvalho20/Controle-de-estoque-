from pathlib import Path
from datetime import datetime, timedelta

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID

BASE_DIR = Path(__file__).parent
CERTS_DIR = BASE_DIR / "certs"
CERTS_DIR.mkdir(exist_ok=True)

def write_pem(path: Path, data: bytes) -> None:
    path.write_bytes(data)
    print(f"Wrote: {path}")

def create_key(bits: int = 2048) -> rsa.RSAPrivateKey:
    return rsa.generate_private_key(public_exponent=65537, key_size=bits)

def main() -> None:
    # CA key and cert
    ca_key = create_key(bits=4096)
    ca_subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "BR"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "SP"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "SaoPaulo"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "MinhaCA"),
        x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "TI"),
        x509.NameAttribute(NameOID.COMMON_NAME, "MinhaCA"),
    ])
    ca_cert = (
        x509.CertificateBuilder()
        .subject_name(ca_subject)
        .issuer_name(ca_subject)
        .public_key(ca_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.utcnow() - timedelta(days=1))
        .not_valid_after(datetime.utcnow() + timedelta(days=3650))
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(private_key=ca_key, algorithm=hashes.SHA256())
    )

    write_pem(CERTS_DIR / "ca.key", ca_key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()
    ))
    write_pem(CERTS_DIR / "ca.pem", ca_cert.public_bytes(serialization.Encoding.PEM))

    # Server key and CSR-like cert signed by CA
    server_key = create_key(bits=2048)
    server_subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "BR"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "SP"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "SaoPaulo"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "MinhaEmpresa"),
        x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "Web"),
        x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
    ])
    alt_names = x509.SubjectAlternativeName([
        x509.DNSName("localhost"),
        x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
    ])
    server_cert = (
        x509.CertificateBuilder()
        .subject_name(server_subject)
        .issuer_name(ca_cert.subject)
        .public_key(server_key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.utcnow() - timedelta(days=1))
        .not_valid_after(datetime.utcnow() + timedelta(days=825))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
        .add_extension(alt_names, critical=False)
        .sign(private_key=ca_key, algorithm=hashes.SHA256())
    )

    write_pem(CERTS_DIR / "server.key", server_key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()
    ))
    write_pem(CERTS_DIR / "server.crt", server_cert.public_bytes(serialization.Encoding.PEM))

if __name__ == "__main__":
    import ipaddress
    main()

