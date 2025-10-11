import pytest
from backend.utils.barcode_generator import (
    generate_qr_code,
    generate_barcode,
    generate_product_qr,
    generate_invoice_qr
)


class TestQRCodeGeneration:
    def test_generate_qr_code(self):
        data = "Test QR Code Data"
        qr_code = generate_qr_code(data)
        
        assert qr_code is not None
        assert qr_code.startswith("data:image/png;base64,")
        assert len(qr_code) > 50
    
    def test_generate_qr_code_with_custom_size(self):
        data = "Custom Size QR"
        qr_code = generate_qr_code(data, size=15)
        
        assert qr_code is not None
        assert qr_code.startswith("data:image/png;base64,")
    
    def test_generate_product_qr(self):
        qr_code = generate_product_qr(
            product_id=1,
            product_name="Test Product",
            sku="SKU-001"
        )
        
        assert qr_code is not None
        assert qr_code.startswith("data:image/png;base64,")
    
    def test_generate_invoice_qr(self):
        qr_code = generate_invoice_qr(
            invoice_number="INV-001",
            total=1000.00,
            customer_name="Test Customer"
        )
        
        assert qr_code is not None
        assert qr_code.startswith("data:image/png;base64,")


class TestBarcodeGeneration:
    def test_generate_barcode(self):
        code = "1234567890"
        barcode_img = generate_barcode(code)
        
        assert barcode_img is not None
        assert barcode_img.startswith("data:image/png;base64,")
    
    def test_generate_barcode_different_type(self):
        code = "TESTCODE"
        barcode_img = generate_barcode(code, barcode_type='code39')
        
        assert barcode_img is not None
        assert barcode_img.startswith("data:image/png;base64,")
