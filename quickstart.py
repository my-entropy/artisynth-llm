#!/usr/bin/env python3
"""
Quick start script for ArtiSynth LLM Modifier
This script helps you get started with the tool.
"""

import os
import sys
import subprocess
from pathlib import Path


def check_dependencies():
    """Check if required packages are installed."""
    print("📋 Checking dependencies...\n")
    
    try:
        import google.genai
        print("✅ google-genai is installed")
        return True
    except ImportError:
        print("❌ google-genai is NOT installed")
        print("\n   Install with: pip install google-genai")
        return False


def check_api_key():
    """Check if API key is configured."""
    print("\n🔐 Checking API key configuration...\n")
    
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

    if api_key:
        print("✅ GOOGLE_API_KEY environment variable is set")
        print(f"   Key (first 10 chars): {api_key[:10]}...")
        return True
    else:
        print("❌ GOOGLE_API_KEY environment variable is NOT set")
        print("\n   Steps to set it:")
        print("   1. Go to https://aistudio.google.com/apikey")
        print("   2. Create a new API key")
        print("   3. Copy the key and run:")
        print("")
        if sys.platform == "win32":
            print("      PowerShell: $env:GOOGLE_API_KEY = 'your-key-here'")
            print("      Cmd:        set GOOGLE_API_KEY=your-key-here")
        else:
            print("      export GOOGLE_API_KEY='your-key-here'")
        print("")
        return False


def test_api_connection():
    """Test if we can connect to Gemini API."""
    print("\n🔗 Testing API connection...\n")
    
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("⏭️  Skipping (API key not set)")
        return False
    
    try:
        from google import genai

        client = genai.Client(api_key=api_key)
        model = os.getenv("ARTISYNTH_LLM_MODEL", "gemini-3.6-flash")
        response = client.models.generate_content(
            model=model,
            contents="Say 'Hello from ArtiSynth!' in one sentence.",
        )
        
        print("✅ API connection successful!")
        print(f"   Response: {response.text[:100]}...")
        return True
    except Exception as e:
        print(f"❌ API connection failed: {str(e)}")
        return False


def show_usage():
    """Show basic usage instructions."""
    print("\n" + "="*70)
    print("📚 QUICK START GUIDE")
    print("="*70)
    
    print("""
1️⃣  BASIC USAGE:

   python artisynth_llm_modifier.py <model_file> "<modification>"
   
   Example:
   python artisynth_llm_modifier.py MyModel.java "Add damping to rigid bodies"

2️⃣  SAVE OUTPUT:

   python artisynth_llm_modifier.py model.java "Modify constraints" --output result.json

3️⃣  INTERACTIVE MODE:

   python artisynth_llm_modifier.py model.java "Add FEM" --interactive

4️⃣  USE IN PYTHON:

   from artisynth_llm_modifier import ArtiSynthLLMModifier
   
   modifier = ArtiSynthLLMModifier()
   result = modifier.modify_model("model.java", "Add forces")
   print(result["code_changes"])

5️⃣  RUN EXAMPLES:

   python examples.py           # Run all examples
   python examples.py 1         # Run example 1

📖 For more details, see README_ARTISYNTH_LLM.md or SETUP_GUIDE.md
""")


def main():
    """Run the quick start wizard."""
    print("\n" + "="*70)
    print("🚀 ArtiSynth LLM Modifier - Quick Start")
    print("="*70)
    
    checks = {
        "Dependencies": check_dependencies(),
        "API Key": check_api_key(),
    }
    
    if checks["Dependencies"] and checks["API Key"]:
        api_ok = test_api_connection()
        if api_ok:
            print("\n" + "="*70)
            print("✅ Everything is set up! Ready to go!")
            print("="*70)
        else:
            print("\n⚠️  API connection failed. Check your API key.")
    
    show_usage()
    
    # Try to run a simple example
    if checks["Dependencies"] and checks["API Key"]:
        print("\n" + "="*70)
        response = input("Would you like to run example 1? (y/n): ").lower().strip()
        
        if response == 'y':
            print("="*70)
            print("\n Running example 1...\n")
            try:
                subprocess.run([sys.executable, "examples.py", "1"], check=True)
            except subprocess.CalledProcessError:
                print("\n❌ Example failed. Check your setup.")
            except FileNotFoundError:
                print("\n❌ examples.py not found in current directory")


if __name__ == "__main__":
    main()
