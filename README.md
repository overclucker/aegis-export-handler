# aegis-export-handler

Convert Aegis Authenticator exports to TOTP links and QR codes.

## Description

This tool parses unencrypted Aegis JSON exports and converts them to:
- TOTP provisioning URIs (otpauth:// links)
- QR code images for easy import into other authenticator apps

## Installation

```bash
# From project root
pip install --user .
```

## Usage

```bash
# Use default files (aegis_export.txt -> aegis_export_output.txt, aegis_export_qrcodes/)
aegis-export-handler

# Specify input file (my_aegis_export.json -> aegis_export_output.txt, aegis_export_qrcodes/)
aegis-export-handler -i my_aegis_export.json

# Customize all options (aegis_export.json -> my_links.txt, my_qrcodes/)
aegis-export-handler -i aegis_export.json -o my_links.txt -d my_qrcodes/
```

### Options

- `-i, --input-file`: Aegis JSON export file (default: aegis_export.txt)
- `-o, --otpauth-file`: Output file for TOTP links (default: aegis_export_output.txt)
- `-d, --qrcode-directory`: Output directory for QR code images (default: aegis_export_qrcodes)

## Requirements

- Python 3.8+
- pyotp
- qrcode[pil]

## License

GPL-3.0-or-later