import requests
import json

BACKEND_URL = "http://localhost:5000"

def test_health():
    print("\n" + "="*70)
    print("🏥 Testing Health Check")
    print("="*70)
    
    try:
        response = requests.get(f"{BACKEND_URL}/health")
        if response.status_code == 200:
            print("✅ Backend is running!")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to backend!")
        print("Make sure you started the server with: python app.py")
        return False

def test_translation():
    print("\n" + "="*70)
    print("🔄 Testing Translation")
    print("="*70)
    
    test_cases = [
        {"text": "Hello, how are you?", "source_lang": "en", "target_lang": "hi"},
        {"text": "Hello world", "source_lang": "en", "target_lang": "es"},
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\nTest {i}: {test['source_lang']} → {test['target_lang']}")
        print(f"Input: {test['text']}")
        
        try:
            response = requests.post(
                f"{BACKEND_URL}/translate",
                json=test,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Translation: {result['translation']}")
            else:
                print(f"❌ Error: {response.status_code}")
                print(f"Response: {response.text}")
        except Exception as e:
            print(f"❌ Exception: {e}")

def main():
    print("\n🧪 BACKEND TESTING SUITE")
    print("="*70)
    
    if not test_health():
        print("\n❌ Backend is not running. Start it with: python app.py")
        return
    
    test_translation()
    
    print("\n✅ TESTING COMPLETE!")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()
