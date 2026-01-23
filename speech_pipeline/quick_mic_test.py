"""
Quick Microphone Test - Run this FIRST to check your mic!
"""
import sounddevice as sd
import numpy as np
import time

def quick_mic_test():
    print("=" * 70)
    print("🎤 QUICK MICROPHONE TEST")
    print("=" * 70)
    
    # List devices
    print("\n📋 Available Audio Devices:")
    print("-" * 70)
    devices = sd.query_devices()
    print(devices)
    
    # Get default input
    print("\n🎤 Default Input Device:")
    print("-" * 70)
    try:
        default_input = sd.query_devices(kind='input')
        print(f"Name: {default_input['name']}")
        print(f"Channels: {default_input['max_input_channels']}")
        print(f"Sample Rate: {default_input['default_samplerate']} Hz")
    except Exception as e:
        print(f"❌ Error getting default device: {e}")
        return False
    
    # Quick recording test
    print("\n🔴 Recording Test (3 seconds)")
    print("-" * 70)
    print("🗣️  SPEAK NOW! Say: 'Hello, this is a test'")
    print("Recording starts in 2 seconds...")
    time.sleep(2)
    
    duration = 3
    sample_rate = 16000
    
    try:
        print(f"\n🔴 RECORDING NOW! Speak clearly...")
        audio = sd.rec(
            int(sample_rate * duration),
            samplerate=sample_rate,
            channels=1,
            dtype='float32',
            blocking=True
        )
        print("✅ Recording completed!\n")
        
        # Analyze audio
        print("📊 Audio Analysis:")
        print("-" * 70)
        
        max_amplitude = np.max(np.abs(audio))
        rms = np.sqrt(np.mean(audio**2))
        non_silent = np.count_nonzero(np.abs(audio) > 0.001)
        total_samples = len(audio)
        
        print(f"Max amplitude: {max_amplitude:.6f}")
        print(f"RMS (loudness): {rms:.6f}")
        print(f"Non-silent samples: {non_silent:,} / {total_samples:,}")
        print(f"Active audio: {(non_silent/total_samples)*100:.1f}%")
        
        # Diagnosis
        print("\n🔍 DIAGNOSIS:")
        print("-" * 70)
        
        if max_amplitude < 0.001:
            print("❌ CRITICAL: NO AUDIO DETECTED!")
            print("\n🔧 IMMEDIATE FIXES NEEDED:")
            print("   1. Check if microphone is MUTED (look for red X icon)")
            print("   2. Right-click speaker icon → Open Sound Settings")
            print("   3. Go to 'Input' section")
            print("   4. Make sure correct microphone is selected")
            print("   5. Test microphone - speak and watch the blue bar move")
            print("   6. Set volume to 80-100%")
            print("\n   Windows Settings Path:")
            print("   Settings > System > Sound > Input > Choose input device")
            return False
            
        elif max_amplitude < 0.01:
            print("⚠️  WARNING: AUDIO TOO QUIET!")
            print(f"   Your max amplitude: {max_amplitude:.6f}")
            print(f"   Recommended minimum: 0.01")
            print(f"   You need to increase volume by ~{int((0.01/max_amplitude)*100)}%")
            print("\n🔧 HOW TO FIX:")
            print("   1. Right-click speaker icon → Open Sound Settings")
            print("   2. Under 'Input', click your microphone")
            print("   3. Increase 'Input volume' slider to 80-100%")
            print("   4. Enable 'Microphone boost' if available")
            print("   5. Speak louder and closer to microphone (6-10 inches)")
            return False
            
        elif max_amplitude < 0.05:
            print("⚠️  Audio detected but on the low side")
            print(f"   Max amplitude: {max_amplitude:.6f}")
            print(f"   Recommended: > 0.05 for best results")
            print("\n💡 SUGGESTION:")
            print("   Consider increasing microphone volume by 20-30%")
            print("   This will improve transcription accuracy")
            return True
            
        else:
            print("✅ EXCELLENT! Your microphone is working perfectly!")
            print(f"   Max amplitude: {max_amplitude:.6f}")
            print(f"   RMS: {rms:.6f}")
            print(f"   Audio quality: GOOD")
            return True
            
    except Exception as e:
        print(f"\n❌ RECORDING FAILED: {e}")
        print("\n🔧 POSSIBLE SOLUTIONS:")
        print("   1. Grant microphone permission to Python/Terminal")
        print("   2. Check Windows Privacy Settings:")
        print("      Settings > Privacy > Microphone > Allow apps")
        print("   3. Try running PowerShell as Administrator")
        print("   4. Check if another app is using the microphone")
        return False

def check_permissions():
    print("\n\n" + "=" * 70)
    print("🔐 MICROPHONE PERMISSIONS CHECK")
    print("=" * 70)
    print("\nWindows 10/11 - Enable Microphone Access:")
    print("\n1️⃣  Press Windows key + I (opens Settings)")
    print("2️⃣  Go to: Privacy & Security → Microphone")
    print("3️⃣  Enable: 'Microphone access'")
    print("4️⃣  Enable: 'Let apps access your microphone'")
    print("5️⃣  Enable: 'Let desktop apps access your microphone'")
    print("\nOR use this shortcut:")
    print("   Settings > Privacy > Microphone")

if __name__ == "__main__":
    print("\n🚀 Starting Quick Microphone Test...\n")
    
    success = quick_mic_test()
    
    if not success:
        check_permissions()
        print("\n" + "=" * 70)
        print("⚠️  MICROPHONE NOT WORKING PROPERLY")
        print("=" * 70)
        print("\n❌ DO NOT run main.py until you fix the microphone issue!")
        print("✅ After fixing, run this test again to verify")
        print("=" * 70 + "\n")
    else:
        print("\n" + "=" * 70)
        print("✅ MICROPHONE TEST PASSED!")
        print("=" * 70)
        print("\n🎉 Your microphone is working!")
        print("\n📋 NEXT STEPS:")
        print("   1. ✅ Microphone test passed")
        print("   2. Run: python main.py")
        print("   3. Speak clearly in English or Hindi")
        print("=" * 70 + "\n")