import qrcode
from io import BytesIO

def generate_order_qr(order_ref: str, site_domain: str) -> bytes:
    """
    Generate QR code that links to the order detail page.
    Returns raw PNG bytes (ready for base64 encoding).
    """
    url = f"https://exceltech.com.bd/order/{order_ref}/"

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(url)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)
    
    return buffer.getvalue()   # returns bytes