
import os
from dotenv import load_dotenv
from google import genai
from PIL import Image

# Load API key from .env
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Initialize Gemini
client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.5-flash-lite"


# PPE analysis function
def analyze_ppe(image_path):

    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    # Open image
    with Image.open(image_path) as img:
        image = img.convert("RGB")

    # Instructions for PPE detection
    prompt = """
    You are an AI-based PPE inspection assistant.

    Carefully inspect the person in the given image.

    Check the following four safety items:

    1. Safety Helmet
    2. Safety Shoes
    3. Safety Gloves
    4. Safety Vest

    IMPORTANT INSTRUCTIONS:

    GENERAL:
    - Only identify items that are clearly visible.
    - Do not guess or assume that an item is present.
    - Use Detected, Missing, or Unknown.

    HELMET:
    - Check whether a proper safety helmet is worn.
    - Do not consider ordinary caps as safety helmets.

    SAFETY SHOES:
    - Check whether safety shoes are visible.
    - Do not assume normal footwear is safety footwear.

    GLOVES:
    - Carefully inspect both hands and fingers.
    - Look for gloves covering the hands.
    - Do not confuse bare skin with gloves.
    - If gloves are clearly visible, return Detected.
    - If bare hands are clearly visible, return Missing.
    - If hands are hidden, blurred, or too small to inspect,
      return Unknown.

    SAFETY VEST:
    - Check whether a high-visibility safety vest is worn.
    - Do not consider ordinary clothing as a safety vest.

    STATUS RULES:
    - Detected: Item is clearly visible.
    - Missing: Item is clearly absent or bare body parts are visible.
    - Unknown: Item cannot be inspected properly.

    OVERALL STATUS:
    - SAFE only when all four items are Detected.
    - Otherwise, return UNSAFE.

    Return ONLY valid JSON.
    Do not include Markdown or explanations.

    Use exactly this format:

    {
        "helmet": "Detected",
        "safety_shoes": "Detected",
        "gloves": "Detected",
        "vest": "Detected",
        "overall_status": "SAFE"
    }
    """

    # Send image to Gemini
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[prompt, image]
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return response.text.strip()
