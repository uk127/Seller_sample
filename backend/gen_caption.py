import os
import base64
from PIL import Image
import torch
from transformers import BlipProcessor, BlipForConditionalGeneration
import google.generativeai as genai
from rembg import remove
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Disable HF symlink warning
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

# Load BLIP model
processor = BlipProcessor.from_pretrained(
    "Salesforce/blip-image-captioning-base",
    use_fast=False
)
model = BlipForConditionalGeneration.from_pretrained(
    "Salesforce/blip-image-captioning-base"
)

# Functions
def remove_background(input_path, output_path):
    with open(input_path, "rb") as i:
        input_image = i.read()
    output_image = remove(input_image)
    with open(output_path, "wb") as o:
        o.write(output_image)
    return output_path

def generate_caption(image_path):
    image = Image.open(image_path).convert("RGB")
    inputs = processor(images=image, return_tensors="pt")
    
    with torch.no_grad():
        output = model.generate(**inputs)
    
    caption = processor.decode(output[0], skip_special_tokens=True)
    return caption

def generate_title_description(caption):
    title = caption
    if title.startswith("a "):
        title = title[2:]
    elif title.startswith("an "):
        title = title[3:]
    title = title.capitalize()[:60]
    
    description = (
        f"This product features {caption}. "
        f"It is of high quality and perfect for everyday use. "
        f"Suitable for customers looking for reliability and value. "
        f"Can be used, worn, or enjoyed in multiple ways according to your needs."
    )
    return title, description

def generate_product_content(image_path):
    # Remove background
    bg_removed_path = os.path.join(os.path.dirname(image_path), 'bg_removed_' + os.path.basename(image_path))
    remove_background(image_path, bg_removed_path)

    caption = generate_caption(bg_removed_path)
    title, description = generate_title_description(caption)

    # Generate AI title and description
    api_key = os.getenv("GENAI_API_KEY")  # Replace with actual API key
    ai_output = generate_ai_output(caption, api_key)
    # Parse AI output
    lines = ai_output.strip().split('\n')
    ai_title = lines[0].replace('Title: ', '').strip() if lines else ''
    ai_description = lines[1].replace('Description: ', '').strip() if len(lines) > 1 else ''
    ai_category = lines[2].replace('Category: ', '').strip() if len(lines) > 2 else ''

    # Get bg removed image as base64
    with open(bg_removed_path, 'rb') as f:
        bg_removed_data = f.read()
    bg_removed_b64 = base64.b64encode(bg_removed_data).decode('utf-8')

    # Clean up
    os.remove(bg_removed_path)

    return {
        "caption": caption,
        "title": title,
        "description": description,
        "ai_title": ai_title,
        "ai_description": ai_description,
        "ai_category": ai_category,
        "bg_removed_image": f"data:image/png;base64,{bg_removed_b64}"
    }

def generate_ai_output(caption, api_key):
    client = genai.Client(api_key=api_key)
    prompt = f"""
    You are an AI that generates **one single e-commerce product title, description, and category** from a product caption.
    The output should be **concise, clear, and ready to use** for an online store.

    Product caption: '{caption}'

    Return output in this exact format and **do not leave any field blank**:

    Title: <single product title>
    Description: <single product description in 3 to 5 lines, each line being a complete sentence, highlighting key features, usage, and benefits>
    Category: <most appropriate product category based on the product>

    Example:
    Product caption: 'Two fresh tomatoes'
    Title: Fresh Red Tomatoes (2-Pack)
    Description: Enjoy the vibrant taste and versatile use of these two fresh, ripe red tomatoes. Perfect for salads, cooking, or snacking. High quality and farm-fresh. Ideal for daily use in your kitchen.
    Category: Fruits & Vegetables
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
    )
    return response.text

# Main
if __name__ == "__main__":
    input_path = "apple.jpg"          # original image
    output_path = "output_gen.png"        # background removed image
    
    # Step 1: Remove background
    bg_removed_path = remove_background(input_path, output_path)
    
    # Step 2 & 3: Generate caption, title & description
    result = generate_product_content(bg_removed_path)
    
    print("Caption:", result["caption"])
    print("Title:", result["title"])
    print("Description:", result["description"])
    
    # Step 4: Optionally send to GenAI for refined output
    API_KEY = "AIz"  # replace with your actual key
    ai_output = generate_ai_output(result["caption"], API_KEY)
    print("AI Output:", ai_output)
