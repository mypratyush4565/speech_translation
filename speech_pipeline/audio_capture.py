import sounddevice as sd
import numpy as np
import queue
import threading
import time

class AudioCapture:
    def __init__(self, sample_rate=16000, chunk_duration=3, device=None):
        self.sample_rate = sample_rate
        self.chunk_duration = chunk_duration
        self.device = device
        self.audio_queue = queue.Queue(maxsize=10)
        self.stop_event = threading.Event()
        self.recording_active = False
        self.buffer = []  # MOVED: Make buffer instance variable
        self.lock = threading.Lock()  # ADD: Thread-safe buffer access
        
        # Print device info
        if device is not None:
            try:
                device_info = sd.query_devices(device)
                print(f"🎤 Using device #{device}: {device_info['name']}")
            except:
                print(f"⚠️ Device #{device} not found, using default")
                self.device = None

    def start_recording(self):
        """Start recording with callback-based streaming"""
        self.stop_event.clear()
        self.recording_active = True
        self.buffer = []  # RESET: Clear buffer on start
        
        print("🎤 Recording started...")
        print(f"✅ Sample rate: {self.sample_rate} Hz")
        print(f"✅ Chunk duration: {self.chunk_duration} seconds\n")
        
        # Start recording thread
        self.thread = threading.Thread(target=self._record_stream, daemon=True)
        self.thread.start()

    def _record_stream(self):
        """Record using stream with callback"""
        chunk_samples = int(self.sample_rate * self.chunk_duration)
        
        def audio_callback(indata, frames, time_info, status):
            """Called for each audio block"""
            if status:
                print(f"⚠️ Stream status: {status}")
            
            # FIXED: Thread-safe buffer access
            with self.lock:
                # Add audio to buffer
                self.buffer.extend(indata[:, 0].copy())
                
                # When we have enough samples, create a chunk
                while len(self.buffer) >= chunk_samples:  # CHANGED: while instead of if
                    chunk = np.array(self.buffer[:chunk_samples], dtype=np.float32)
                    self.buffer = self.buffer[chunk_samples:]  # FIXED: Reassign instead of slice
                    
                    # Check audio quality
                    max_amp = np.max(np.abs(chunk))
                    
                    try:
                        self.audio_queue.put(chunk, block=False)
                        if max_amp > 0.01:
                            print(f"📊 Captured: max_amp={max_amp:.4f}, buffer_size={len(self.buffer)}")
                        else:
                            print(f"⚠️ Quiet: max_amp={max_amp:.6f}, buffer_size={len(self.buffer)}")
                    except queue.Full:
                        print("⚠️ Queue full, dropping chunk")
        
        try:
            # Open audio stream with specified device
            with sd.InputStream(
                samplerate=self.sample_rate,
                device=self.device,
                channels=1,
                dtype='float32',
                callback=audio_callback,
                blocksize=1024  # Smaller blocksize for more responsive streaming
            ):
                print("🎙️ Audio stream LIVE - speak now!\n")
                
                while not self.stop_event.is_set():
                    time.sleep(0.1)
                    
        except Exception as e:
            print(f"❌ Stream error: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.recording_active = False
            print("\n🛑 Audio stream closed")

    def stop_recording(self):
        """Stop recording"""
        print("\n🛑 Stopping recording...")
        self.stop_event.set()
        self.recording_active = False
        
        if hasattr(self, 'thread'):
            self.thread.join(timeout=2.0)
        
        # Clear queue and buffer
        with self.lock:
            self.buffer.clear()
        
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break
        
        print("✅ Recording stopped\n")

    def get_audio_chunk(self, timeout=1.5):
        """Get next audio chunk from queue"""
        try:
            chunk = self.audio_queue.get(timeout=timeout)
            print(f"📥 Retrieved chunk from queue (queue size: {self.audio_queue.qsize()})")
            return chunk
        except queue.Empty:
            return None
    
    def is_recording(self):
        """Check if recording is active"""
        return self.recording_active


def list_devices():
    """Helper function to list all input devices"""
    print("=" * 70)
    print("🎤 AVAILABLE INPUT DEVICES")
    print("=" * 70)
    
    devices = sd.query_devices()
    input_devices = []
    
    for i, device in enumerate(devices):
        if device['max_input_channels'] > 0:
            marker = "→" if i == sd.default.device[0] else " "
            print(f"{marker} [{i}] {device['name']}")
            input_devices.append(i)
    
    print("=" * 70)
    return input_devices