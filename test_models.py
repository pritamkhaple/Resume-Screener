# Paste your API key below to check Gemini Models for the key
# import google.generativeai as genai
# genai.configure(api_key="AIzaSyASMFqq6aVlIEpT_0GYtpPErFk00tkKLfU")

# print("Checking available models...")
# for m in genai.list_models():
#     if 'generateContent' in m.supported_generation_methods:
#         print(f"✅ FOUND: {m.name}")


# Paste your API key below to check Groak Models for the key
# Groak API Key: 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
import os
from litellm import model_list

# Set your key here to check
os.environ["GROQ_API_KEY"] = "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"

print("Available Groq Models:")
for model in model_list:
    if "groq" in model:
        print(f"✅ {model}")


# Available Groq Models:
# ✅ groq/qwen/qwen3-32b
# ✅ groq/openai/gpt-oss-120b
# ✅ groq/gemma-7b-it
# ✅ groq/meta-llama/llama-4-maverick-17b-128e-instruct
# ✅ groq/llama-3.3-70b-versatile
# ✅ groq/openai/gpt-oss-safeguard-20b
# ✅ groq/meta-llama/llama-4-scout-17b-16e-instruct
# ✅ groq/whisper-large-v3-turbo
# ✅ groq/whisper-large-v3
# ✅ groq/meta-llama/llama-guard-4-12b
# ✅ groq/llama-3.1-8b-instant
# ✅ groq/playai-tts
# ✅ groq/moonshotai/kimi-k2-instruct-0905
# ✅ groq/openai/gpt-oss-20b



# GEMINI Free Models list

# ✅ FOUND: models/gemini-2.5-flash
# ✅ FOUND: models/gemini-2.5-pro
# ✅ FOUND: models/gemini-2.0-flash
# ✅ FOUND: models/gemini-2.0-flash-001
# ✅ FOUND: models/gemini-2.0-flash-lite-001
# ✅ FOUND: models/gemini-2.0-flash-lite
# ✅ FOUND: models/gemini-2.5-flash-preview-tts
# ✅ FOUND: models/gemini-2.5-pro-preview-tts
# ✅ FOUND: models/gemma-3-1b-it
# ✅ FOUND: models/gemma-3-4b-it
# ✅ FOUND: models/gemma-3-12b-it
# ✅ FOUND: models/gemma-3-27b-it
# ✅ FOUND: models/gemma-3n-e4b-it
# ✅ FOUND: models/gemma-3n-e2b-it
# ✅ FOUND: models/gemini-flash-latest
# ✅ FOUND: models/gemini-flash-lite-latest
# ✅ FOUND: models/gemini-pro-latest
# ✅ FOUND: models/gemini-2.5-flash-lite
# ✅ FOUND: models/gemini-2.5-flash-image
# ✅ FOUND: models/gemini-2.5-flash-lite-preview-09-2025
# ✅ FOUND: models/gemini-3-pro-preview
# ✅ FOUND: models/gemini-3-flash-preview
# ✅ FOUND: models/gemini-3.1-pro-preview
# ✅ FOUND: models/gemini-3.1-pro-preview-customtools
# ✅ FOUND: models/gemini-3.1-flash-lite-preview
# ✅ FOUND: models/gemini-3-pro-image-preview
# ✅ FOUND: models/nano-banana-pro-preview
# ✅ FOUND: models/gemini-3.1-flash-image-preview
# ✅ FOUND: models/lyria-3-clip-preview
# ✅ FOUND: models/lyria-3-pro-preview
# ✅ FOUND: models/gemini-robotics-er-1.5-preview
# ✅ FOUND: models/gemini-2.5-computer-use-preview-10-2025
# ✅ FOUND: models/deep-research-pro-preview-12-2025

# Groak API Key: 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