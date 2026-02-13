# test_gemini_models.py
import google.generativeai as genai

genai.configure(api_key='AIzaSyDzHLDdT_8SdNfyzVg4h0BPYp-xPhwkFlw')

print("=" * 60)
print("AVAILABLE MODELS FOR YOUR API KEY:")
print("=" * 60)

for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"\n✅ Model: {model.name}")
        print(f"   Display: {model.display_name}")
        print(f"   Description: {model.description}")