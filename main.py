from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import requests
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app) # Crucial for mobile-to-laptop connection

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
HF_TOKEN = os.getenv("HF_TOKEN")

# The Vision Model on Hugging Face
HF_API_URL = "https://api-inference.huggingface.co/models/meta-llama/Llama-3.2-11B-Vision-Instruct"

@app.route('/scan', methods=['POST'])
def scan_label():
    data = request.json
    image_data = data.get('image') # Base64 string
    allergies = data.get('allergies', 'None')

    # 1. Ask Hugging Face to read the label
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    hf_payload = {"inputs": image_data}
    
    hf_response = requests.post(HF_API_URL, headers=headers, json=hf_payload)
    vision_text = hf_response.json()[0].get('generated_text', '')

    # 2. Ask Groq to verify safety
    completion = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": f"User is allergic to: {allergies}. Identify if ingredients are safe. Return JSON: {{'safe': bool, 'reason': 'str' }}"},
            {"role": "user", "content": f"Ingredients: {vision_text}"}
        ],
        response_format={"type": "json_object"}
    )

    return completion.choices[0].message.content

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)