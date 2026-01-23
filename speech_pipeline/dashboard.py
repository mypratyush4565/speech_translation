import json
from datetime import datetime
import os

class DashboardLogger:
    """
    Log pipeline events to JSON file for monitoring and debugging
    """
    def __init__(self, log_file="session_log.json"):
        self.log_file = log_file
        self.logs = []
        self.session_start = datetime.now()
        
        # Log session start
        self.log_event("session_start", {
            "timestamp": self.session_start.isoformat(),
            "version": "1.0"
        })
    
    def log_event(self, event_type, data):
        """
        Log an event with timestamp
        
        Args:
            event_type: Type of event (str) - e.g., 'transcription', 'translation', 'error'
            data: Event data (dict)
        """
        entry = {
            'timestamp': datetime.now().isoformat(),
            'type': event_type,
            'data': data
        }
        self.logs.append(entry)
        print(f"📝 Logged: {event_type}")
    
    def log_transcription(self, text, language, latency, confidence):
        """Log transcription result"""
        self.log_event("transcription", {
            'text': text[:100] + '...' if len(text) > 100 else text,
            'language': language,
            'latency': latency,
            'confidence': confidence
        })
    
    def log_translation(self, src_text, tgt_text, src_lang, tgt_lang, latency):
        """Log translation result"""
        self.log_event("translation", {
            'source_text': src_text[:100] + '...' if len(src_text) > 100 else src_text,
            'target_text': tgt_text[:100] + '...' if len(tgt_text) > 100 else tgt_text,
            'source_language': src_lang,
            'target_language': tgt_lang,
            'latency': latency
        })
    
    def log_error(self, error_type, error_message, details=None):
        """Log error event"""
        error_data = {
            'error_type': error_type,
            'error_message': str(error_message)
        }
        if details:
            error_data['details'] = details
        
        self.log_event("error", error_data)
    
    def log_chunk_processed(self, chunk_num, total_chunks, chunk_size):
        """Log chunk processing"""
        self.log_event("chunk_processed", {
            'chunk_number': chunk_num,
            'total_chunks': total_chunks,
            'chunk_size': chunk_size
        })
    
    def log_language_detected(self, text, language, is_mixed, confidence):
        """Log language detection"""
        self.log_event("language_detected", {
            'text': text[:100] + '...' if len(text) > 100 else text,
            'language': language,
            'is_code_mixed': is_mixed,
            'confidence': confidence
        })
    
    def save_logs(self, verbose=True):
        """
        Save logs to JSON file
        
        Args:
            verbose: Print summary if True
        """
        try:
            # Create directory if it doesn't exist
            directory = os.path.dirname(self.log_file)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            # Add session end event
            session_duration = (datetime.now() - self.session_start).total_seconds()
            self.log_event("session_end", {
                "duration_seconds": session_duration,
                "total_events": len(self.logs)
            })
            
            # Write logs
            with open(self.log_file, 'w') as f:
                json.dump(self.logs, f, indent=2)
            
            if verbose:
                print(f"💾 Logs saved to {self.log_file}")
                self._print_summary()
        
        except Exception as e:
            print(f"❌ Error saving logs: {e}")
    
    def _print_summary(self):
        """Print summary of logged events"""
        event_counts = {}
        for log in self.logs:
            event_type = log['type']
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        print("\n" + "="*60)
        print("📊 SESSION SUMMARY")
        print("="*60)
        print(f"Total events: {len(self.logs)}")
        print("\nEvent breakdown:")
        for event_type, count in sorted(event_counts.items()):
            print(f"  - {event_type}: {count}")
        print("="*60 + "\n")
    
    def get_stats(self):
        """Get statistics from logs"""
        stats = {
            'total_events': len(self.logs),
            'event_types': {},
            'latencies': {},
            'languages': {},
            'errors': []
        }
        
        for log in self.logs:
            event_type = log['type']
            data = log['data']
            
            # Count event types
            stats['event_types'][event_type] = stats['event_types'].get(event_type, 0) + 1
            
            # Extract latencies
            if 'latency' in data:
                if event_type not in stats['latencies']:
                    stats['latencies'][event_type] = []
                stats['latencies'][event_type].append(data['latency'])
            
            # Track languages
            if 'language' in data:
                lang = data['language']
                stats['languages'][lang] = stats['languages'].get(lang, 0) + 1
            
            # Track errors
            if event_type == 'error':
                stats['errors'].append(data)
        
        # Calculate average latencies
        avg_latencies = {}
        for event_type, latencies in stats['latencies'].items():
            if latencies:
                avg_latencies[event_type] = sum(latencies) / len(latencies)
        stats['average_latencies'] = avg_latencies
        
        return stats
    
    def load_logs(self, log_file=None):
        """Load logs from file"""
        file_to_load = log_file or self.log_file
        
        try:
            if not os.path.exists(file_to_load):
                print(f"⚠️ Log file not found: {file_to_load}")
                return []
            
            with open(file_to_load, 'r') as f:
                self.logs = json.load(f)
            
            print(f"✅ Loaded {len(self.logs)} events from {file_to_load}")
            return self.logs
        
        except Exception as e:
            print(f"❌ Error loading logs: {e}")
            return []
    
    def clear_logs(self):
        """Clear all logs"""
        self.logs.clear()
        self.session_start = datetime.now()
        print("🗑️ Logs cleared")