import warnings

# Ignore the specific PyTorch warnings
warnings.filterwarnings(
    "ignore",
    message="dropout option adds dropout after all but last recurrent layer",
    category=UserWarning
)
warnings.filterwarnings(
    "ignore",
    message="`torch.nn.utils.weight_norm` is deprecated in favor of `torch.nn.utils.parametrizations.weight_norm`.",
    category=FutureWarning
)

import torch
import soundfile as sf
from kokoro import KPipeline
import numpy as np
from pathlib import Path
import os

class KokoroTTSApp:
    def __init__(self, lang_code='a', device='auto'):
        """
        Initialize Kokoro TTS Pipeline
        
        Args:
            lang_code: Language code ('a'=American English, 'b'=British, etc.)
            device: 'auto', 'cpu', 'cuda', or 'mps'
        """
        #print("initializing Kokoro TTS...")

        self.pipeline = KPipeline(lang_code=lang_code)
        self.device = device

        self.lang_code = lang_code
        self.sample_rate = 24000  # Default sample rate for Kokoro TTS

        print(f"Pipeline initialized with language code: {lang_code} on device: {device}") 

    
    
    def generate_audio_with_word_timings(self, text: str, voice: str = 'af_heart', speed: float = 1.0):
        """Generate audio WITH word-level timestamps using on_word callback"""

        #add text cleaning here
        #remove parentheses and their contents (import re)

        # Store word timings
        word_timings = []
        full_audio = []
        cumulative_offset = 0.0

    
        
        # Generate audio with word callback
        generator = self.pipeline(
            text, 
            voice=voice,
            speed=speed,
            #split_pattern=r'\\n+',
        )
        
        for i, result in enumerate(generator):
            #gs = result.graphemes
            #ps = result.phonemes
            audio = result.audio.cpu().numpy()

            # Calculate duration of this audio chunk
            chunk_duration = len(audio) / self.sample_rate

            full_audio.append(audio)


            tokens = result.tokens # List[en.MToken]
            for t in tokens:
                if t.start_ts:
                    adjusted_start_ts = t.start_ts + cumulative_offset
                else:
                    adjusted_start_ts = None
                if t.end_ts:
                    adjusted_end_ts = t.end_ts + cumulative_offset
                else:
                    adjusted_end_ts = None
                
                word_timings.append((t.text, adjusted_start_ts, adjusted_end_ts))
                #print(t.text, repr(t.whitespace), adjusted_start_ts, adjusted_end_ts)

            # Update cumulative offset for next chunk
            cumulative_offset += chunk_duration
            #print(f"Chunk {i}: duration={chunk_duration:.3f}s, cumulative_offset={cumulative_offset:.3f}s")

        #print("word_timings:", word_timings)

        if len(full_audio) == 1:
            print(f"Generated audio length: {len(full_audio[0]) / self.sample_rate:.2f} seconds")
            return full_audio[0], word_timings
        elif len(full_audio) > 1:
            concatenated_audio = np.concatenate(full_audio)
            print(f"Generated audio length: {len(concatenated_audio) / self.sample_rate:.2f} seconds")
            return concatenated_audio, word_timings
        
        else:
            print("No audio generated.")
            return np.array([]), word_timings
        
    
    def generate_audio_data(self, text: str, voice: str = 'af_heart', speed: float = 1.0) -> np.ndarray:
        """
        Generate audio data in memory without saving to files
        Returns combined audio as numpy array
        """
        generator = self.pipeline(
            text, 
            voice=voice,
            speed=speed,
            #split_pattern=r'\n+', # Split on multiple newlines
        )

        audio_chunks = []
        total_samples = 0
        # for k, chunk_data in enumerate(generator):
        #     print(f"Generator returns {len(chunk_data)} items:")
        #     for j, item in enumerate(chunk_data):
        #         print(f"  Item {j}: {type(item)} - {getattr(item, 'shape', len(item) if hasattr(item, '__len__') else 'unknown')}")


        for i, (_, _, audio) in enumerate(generator):
            print(f"Chunk {i}: {audio.shape}, dtype={audio.dtype}")
            total_samples += audio.shape[0]
            if hasattr(audio, 'cpu'):
                audio_np = audio.cpu().numpy()
            else:
                audio_np = np.array(audio)
            audio_chunks.append(audio_np)
        #print(f"Total chunks: {len(audio_chunks)}, Total samples: {total_samples}")
        if audio_chunks:
            # Concatenate all audio chunks into a single numpy array
            return np.concatenate(audio_chunks)
            
        else:
            print("No audio generated.")
            return np.array([])

    
    def load_custom_voice(self, voice_path):
        """
        Load a custom voice embedding from a .pt file
        
        Args:
            voice_path: Path to voice embedding .pt file
        """
        try:
            voice_tensor = torch.load(voice_path, weights_only=True)
            print(f"Loaded custom voice from {voice_path}")
            return voice_tensor
        except Exception as e:
            print(f"Error loading voice: {e}")
            return None
        
    
if __name__ == "__main__":
    # Example usage
    tts = KokoroTTSApp(lang_code='a')

    text = "Baseball is a bat-and-ball game played between two opposing teams who take turns batting and fielding."
    audio_array, word_timings = tts.generate_audio_with_word_timings(
        text,
        voice='af_heart', 
        speed=1.0
    )
    sf.write('audio_output/test_output.wav', audio_array, tts.sample_rate)
    print(audio_array, word_timings)
