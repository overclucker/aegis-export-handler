import json
import pyotp
import qrcode
import base64
import hashlib
import argparse
import os
import sys

def handle_export(input_file, output_txt, output_qrs):
    """
    Parses an unencrypted Aegis JSON export and uses pyotp to
    generate provisioning URIs and QR code images.
    """
    try:
        with open(input_file, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
        return
    except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from '{input_file}'. "
              f"Ensure it is an unencrypted Aegis export.")
        return

    otp_links = []
    
    # Create the output directory for QR codes
    if not os.path.exists(output_qrs):
        os.makedirs(output_qrs)

    for entry in data.get('db', {}).get('entries', []):
        if entry.get('type') == 'totp':
            secret = entry['info']['secret']
            issuer = entry.get('issuer', '')
            name = entry.get('name', '')
            algo_str = entry['info'].get('algo', 'SHA1')
            digits = entry['info'].get('digits', 6)
            period = entry['info'].get('period', 30)

            # Aegis exports secrets in base32 format, which pyotp can use
            # directly. Just ensure proper padding
            secret_base32 = secret.upper()
            # Add padding if needed
            missing_padding = len(secret_base32) % 8
            if missing_padding:
                secret_base32 += '=' * (8 - missing_padding)

            # Map the algorithm string from Aegis to a hashlib function
            try:
                algo_map = {
                    'SHA1': hashlib.sha1,
                    'SHA256': hashlib.sha256,
                    'SHA512': hashlib.sha512
                }
                
                digest_algo = algo_map.get(algo_str)
                if not digest_algo:
                    print(f"Unsupported algorithm '{algo_str}' for entry "
                          f"'{name}'. Skipping.")
                    continue

                # The provisioning_uri method handles URL encoding correctly
                totp = pyotp.totp.TOTP(
                    secret_base32,
                    digits=digits,
                    digest=digest_algo,
                    interval=period
                )

            except Exception as e:
                print(f"Error creating TOTP object for entry '{name}': {e}")
                continue
                
            # Create proper account name in format "issuer:name" if issuer
            # exists
            if issuer:
                account_name = f"{issuer}:{name}" if name else issuer
            else:
                account_name = name if name else "Unknown"

            uri = totp.provisioning_uri(name=account_name,
                                        issuer_name=issuer)
            otp_links.append(uri)
            
            # Generate QR code image
            match (bool(issuer), bool(name)):
                case (True, True):
                    qr_filename = f"{issuer.replace(' ', '').lower()}-{name.replace(' ', '').lower()}.png"
                case (True, False):
                    qr_filename = f"{issuer.replace(' ', '').lower()}.png"
                case (False, True):
                    qr_filename = f"{name.replace(' ', '').lower()}.png"
                case (False, False):
                    # Use entry index or secret hash for uniqueness
                    unique_id = hashlib.md5(secret.encode()).hexdigest()[:8]
                    qr_filename = f"unknown_{unique_id}.png"
            img = qrcode.make(uri)
            img.save(os.path.join(output_qrs, qr_filename))

    # Create parent directories for output file
    output_dir = os.path.dirname(output_txt)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Write URIs to a output file
    with open(output_txt, 'w') as f:
        for link in otp_links:
            f.write(link + '\n')
            
    print(f"Successfully converted {len(otp_links)} entries.\n"
          f"TOTP links saved to '{output_txt}'.\n"
          f"QR code images saved to the '{output_qrs}' directory.")

def main():
    parser = argparse.ArgumentParser(
        description='Convert Aegis Authenticator exports to TOTP links and '
                   'QR codes')
    parser.add_argument('-i', '--input-file', default='aegis_export.txt',
                        help='Aegis JSON export file '
                             '(default: aegis_export.txt)')
    parser.add_argument('-o', '--otpauth-file',
                        default='aegis_export_output.txt',
                        help='Output file for TOTP links '
                             '(default: aegis_export_output.txt)')
    parser.add_argument('-d', '--qrcode-directory',
                        default='aegis_export_qrcodes',
                        help='Output directory for QR code images '
                             '(default: aegis_export_qrcodes)')

    # Check if no arguments provided and default file doesn't exist
    if len(sys.argv) < 2 and not os.path.exists('aegis_export.txt'):
        parser.print_help()
        return

    args = parser.parse_args()

    handle_export(args.input_file, args.otpauth_file,
                  args.qrcode_directory)


if __name__ == "__main__":
    main()
