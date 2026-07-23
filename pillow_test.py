from PIL import Image, ImageDraw, ImageFont

def generate_receipt_image(customer_name, receipt_id, today, item_names, item_quantities):

    image = Image.open("images/receipt_template.png")

    draw = ImageDraw.Draw(image)

    font = ImageFont.load_default()

    draw.text((50, 50), f"Receipt ID : {receipt_id}", fill="black", font=font)
    draw.text((50, 80), f"Date : {today}", fill="black", font=font)
    draw.text((50, 110), f"Customer : {customer_name}", fill="black", font=font)

    y = 160

    for item, quantity in zip(item_names, item_quantities):
        draw.text((50, y), f"{item}   x{quantity}", fill="black", font=font)
        y += 25

    total = sum(item_quantities)

    draw.text((50, y + 20), f"Total Items : {total}", fill="black", font=font)

    image.save(f"receipts/{receipt_id}.png")