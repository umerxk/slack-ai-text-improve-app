#!/usr/bin/env python3
"""
Test script for the Slack Text Improvement Bot
This script tests the core functionality without requiring Slack integration
"""

import os
import json
from dotenv import load_dotenv
import openai

# Load environment variables
load_dotenv()

def test_openai_integration():
    """Test OpenAI API integration"""
    print("🧪 Testing OpenAI API integration...")
    
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment variables")
        return False
    
    try:
        # Test with a simple prompt
        test_text = "hi there, how r u doing today?"
        
        prompt = f"""
Analyze the following text and provide 3 different improvement options:

Original text: "{test_text}"

For each improvement, provide:
1. Improved version
2. Brief explanation of what was improved
3. Improvement category (grammar, tone, clarity, style, or combination)

Format your response as JSON:
{{
    "improvements": [
        {{
            "text": "improved version",
            "explanation": "what was improved",
            "category": "improvement type"
        }}
    ]
}}
"""

        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a professional writing assistant that helps improve text quality."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=500,
            temperature=0.7
        )
        
        content = response.choices[0].message.content
        print("✅ OpenAI API response received")
        
        # Try to parse JSON response
        try:
            improvements = json.loads(content)
            print("✅ JSON response parsed successfully")
            print(f"📝 Found {len(improvements.get('improvements', []))} improvement options")
            
            # Display improvements
            for i, improvement in enumerate(improvements.get('improvements', [])[:3]):
                print(f"\n--- Option {i+1} ---")
                print(f"Text: {improvement.get('text', 'N/A')}")
                print(f"Category: {improvement.get('category', 'N/A')}")
                print(f"Explanation: {improvement.get('explanation', 'N/A')}")
                
        except json.JSONDecodeError as e:
            print(f"⚠️  JSON parsing failed: {e}")
            print(f"Raw response: {content[:200]}...")
            return False
            
        return True
        
    except Exception as e:
        print(f"❌ OpenAI API test failed: {e}")
        return False

def test_environment_variables():
    """Test if all required environment variables are set"""
    print("🔧 Testing environment variables...")
    
    required_vars = [
        "SLACK_BOT_TOKEN",
        "SLACK_SIGNING_SECRET", 
        "OPENAI_API_KEY"
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.environ.get(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please copy env.example to .env and fill in your API keys")
        return False
    else:
        print("✅ All required environment variables are set")
        return True

def test_dependencies():
    """Test if all required packages can be imported"""
    print("📦 Testing package dependencies...")
    
    try:
        import flask
        import slack_bolt
        import slack_sdk
        import openai
        import dotenv
        print("✅ All required packages can be imported")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting Slack Bot Tests\n")
    
    tests = [
        ("Dependencies", test_dependencies),
        ("Environment Variables", test_environment_variables),
        ("OpenAI Integration", test_openai_integration)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        print(f"Running: {test_name}")
        print('='*50)
        
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ Test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print(f"\n{'='*50}")
    print("TEST SUMMARY")
    print('='*50)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Your bot is ready to run.")
        print("\nNext steps:")
        print("1. Configure your Slack app with the required permissions")
        print("2. Set up your webhook endpoints")
        print("3. Run: python app.py")
    else:
        print("⚠️  Some tests failed. Please fix the issues before running the bot.")

if __name__ == "__main__":
    main()
