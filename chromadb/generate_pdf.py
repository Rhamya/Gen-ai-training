from reportlab.pdfgen import canvas

def create_mock_manual():
    print("Generating mock product manual PDF...")
    c = canvas.Canvas("sample_product_manual.pdf")
    
    # Page 1
    c.drawString(100, 750, "Device Product Manual")
    c.drawString(100, 730, "Welcome to the device manual.")
    c.showPage()
    
    # Page 2
    c.drawString(100, 750, "Chapter 1: Safety Precautions")
    c.drawString(100, 730, "Always ensure the device is unplugged before cleaning.")
    c.drawString(100, 710, "Do not submerge the device in water.")
    c.showPage()
    
    # Page 3
    c.drawString(100, 750, "Chapter 2: Troubleshooting")
    c.drawString(100, 730, "How to reset the device:")
    c.drawString(100, 710, "To reset the device to factory settings, hold down the power button")
    c.drawString(100, 690, "for 15 seconds until the LED flashes red three times.")
    
    c.save()
    print("sample_product_manual.pdf generated.")

if __name__ == "__main__":
    create_mock_manual()
