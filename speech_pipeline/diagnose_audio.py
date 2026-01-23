"""
CRITICAL DIAGNOSTIC - Find out WHY audio is wrong
"""
import sounddevice as sd
import numpy as np
import time

def list_all_devices():
    """List all audio devices"""
    print("=" * 70)
    print("🔍 ALL AUDIO DEVICES")
    print("=" * 70)
    
    devices = sd.query_devices()
    
    print("\nINPUT DEVICES (Microphones):")
    print("-" * 70)
    
    input_devices = []
    for i, device in enumerate(devices):
        if device['max_input_channels'] > 0:
            marker = ">" if i == sd.default.device[0] else " "
            print(f"{marker} [{i}] {device['name']}")
            print(f"      Channels: {device['max_input_channels']}, Rate: {device['default_samplerate']} Hz")
            input_devices.append(i)
    
    return input_devices

def test_specific_device(device_id):
    """Test a specific audio device"""
    print(f"\n{'='*70}")
    print(f"🎤 TESTING DEVICE #{device_id}")
    print(f"{'='*70}")
    
    try:
        device_info = sd.query_devices(device_id)
        print(f"Device: {device_info['name']}")
        print(f"\n🔴 Recording for 3 seconds...")
        print("🗣️  SPEAK NOW: Say 'Hello, this is a test'\n")
        
        time.sleep(1)
        
        # Record from this specific device
        audio = sd.rec(
            int(16000 * 3),
            samplerate=16000,
            channels=1,
            dtype='float32',
            device=device_id,  # FORCE this device
            blocking=True
        )
        
        # Analyze
        max_amp = np.max(np.abs(audio))
        rms = np.sqrt(np.mean(audio**2))
        
        print(f"✅ Recording complete!")
        print(f"\n📊 Audio Quality:")
        print(f"   Max amplitude: {max_amp:.6f}")
        print(f"   RMS: {rms:.6f}")
        
        if max_amp < 0.001:
            print(f"   ❌ NO AUDIO - This device is not capturing your voice")
            return False, None
        elif max_amp < 0.01:
            print(f"   ⚠️  VERY QUIET - Might not be the right device")
            return False, audio
        else:
            print(f"   ✅ GOOD AUDIO LEVEL!")
            
            # Try transcribing
            print(f"\n🔄 Transcribing to see what it heard...")
            from transcription import WhisperTranscriber
            transcriber = WhisperTranscriber(model_size="base", device="cpu")
            result = transcriber.transcribe(audio.flatten())
            
            print(f"\n🎯 TRANSCRIPTION:")
            print(f"   Text: '{result['text']}'")
            print(f"   Language: {result['language']}")
            print(f"   Confidence: {result['confidence']:.2f}")
            
            if result['text']:
                print(f"\n❓ Did you say: '{result['text']}'?")
                return True, audio
            else:
                print(f"\n⚠️  No speech detected")
                return False, audio
                
    except Exception as e:
        print(f"❌ Error testing device: {e}")
        return False, None

def find_correct_microphone():
    """Find which device is actually your microphone"""
    print("\n" + "=" * 70)
    print("🔎 FINDING YOUR REAL MICROPHONE")
    print("=" * 70)
    print("\nThis will test each input device to find which one")
    print("is actually capturing your voice.\n")
    
    input_devices = list_all_devices()
    
    if not input_devices:
        print("\n❌ NO INPUT DEVICES FOUND!")
        return None
    
    print(f"\n\nFound {len(input_devices)} input devices")
    print("We will test each one to find your microphone\n")
    
    working_devices = []
    
    for device_id in input_devices:
        input(f"\nPress ENTER to test device #{device_id}...")
        worked, audio = test_specific_device(device_id)
        
        if worked:
            working_devices.append(device_id)
            print(f"\n✅ Device #{device_id} is WORKING and capturing your voice!")
        else:
            print(f"\n❌ Device #{device_id} did NOT capture your voice correctly")
    
    return working_devices

def main():
    print("\n🚀 AUDIO DEVICE DIAGNOSTIC")
    print("\nThis will help us find which device is your real microphone\n")
    
    working = find_correct_microphone()
    
    print("\n\n" + "=" * 70)
    print("📊 DIAGNOSTIC COMPLETE")
    print("=" * 70)
    
    if not working:
        print("\n❌ NO WORKING MICROPHONES FOUND!")
        print("\n🔧 SOLUTIONS:")
        print("   1. Check microphone is plugged in")
        print("   2. Check microphone is not muted")
        print("   3. Increase microphone volume to 100%")
        print("   4. Try a different microphone (headset, external USB mic)")
        print("   5. Check Windows Sound Settings:")
        print("      - Right-click speaker icon")
        print("      - Sound settings → Input")
        print("      - Test your microphone - does the blue bar move when you speak?")
    else:
        print(f"\n✅ FOUND {len(working)} WORKING DEVICE(S):")
        for device_id in working:
            device_info = sd.query_devices(device_id)
            print(f"   - Device #{device_id}: {device_info['name']}")
        
        print(f"\n📝 SOLUTION:")
        print(f"   Your microphone is device #{working[0]}")
        print(f"\n   Add this to your code:")
        print(f"   ```python")
        print(f"   # In audio_capture.py, add device parameter:")
        print(f"   self.device_id = {working[0]}  # Your working microphone")
        print(f"   ")
        print(f"   # Then use it when recording:")
        print(f"   sd.InputStream(..., device={working[0]})")
        print(f"   ```")

if __name__ == "__main__":
    main()