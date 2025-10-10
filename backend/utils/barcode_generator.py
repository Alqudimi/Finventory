import qrcode
import barcode
from barcode.writer import ImageWriter
from io import BytesIO
import base64

def generate_qr_code(data: str, size: int = 10) -> str:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=size,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/png;base64,{img_base64}"

def generate_barcode(code: str, barcode_type: str = 'code128') -> str:
    barcode_class = barcode.get_barcode_class(barcode_type)
    barcode_obj = barcode_class(code, writer=ImageWriter())
    
    buffer = BytesIO()
    barcode_obj.write(buffer)
    buffer.seek(0)
    
    img_base64 = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/png;base64,{img_base64}"

def generate_product_qr(product_id: int, product_name: str, sku: str) -> str:
    data = f"Product ID: {product_id}\nName: {product_name}\nSKU: {sku}"
    return generate_qr_code(data)

def generate_invoice_qr(invoice_number: str, total: float, customer_name: str) -> str:
    data = f"Invoice: {invoice_number}\nTotal: ${total:.2f}\nCustomer: {customer_name}"
    return generate_qr_code(data)
