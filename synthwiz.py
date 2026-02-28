#!/usr/bin/env python3
"""
SynthWiz - A Terminal Sound Synthesizer
Generate waves, play melodies, and create sound effects!
"""

import wave
import struct
import math
import os
import sys
from enum import Enum
from typing import List, Tuple, Optional

SAMPLE_RATE = 44100
AMPLITUDE = 32767 // 2

class WaveType(Enum):
    SINE = "sine"
    SQUARE = "square"
    SAWTOOTH = "sawtooth"
    TRIANGLE = "triangle"

NOTE_FREQUENCIES = {
    'C3': 130.81, 'D3': 146.83, 'E3': 164.81, 'F3': 174.61, 'G3': 196.00, 'A3': 220.00, 'B3': 246.94,
    'C4': 261.63, 'D4': 293.66, 'E4': 329.63, 'F4': 349.23, 'G4': 392.00, 'A4': 440.00, 'B4': 493.88,
    'C5': 523.25, 'D5': 587.33, 'E5': 659.25, 'F5': 698.46, 'G5': 783.99, 'A5': 880.00, 'B5': 987.77,
    'C6': 1046.50,
}

class SynthWiz:
    def __init__(self):
        self.current_wave = WaveType.SINE
        self.duration = 0.5
        self.volume = 0.7
        
    def generate_sample(self, frequency: float, t: float, wave_type: WaveType) -> float:
        wave_functions = {
            WaveType.SINE: lambda t: math.sin(2 * math.pi * frequency * t),
            WaveType.SQUARE: lambda t: 1.0 if math.sin(2 * math.pi * frequency * t) >= 0 else -1.0,
            WaveType.SAWTOOTH: lambda t: 2 * (t * frequency - math.floor(0.5 + t * frequency)),
            WaveType.TRIANGLE: lambda t: 2 * abs(2 * (t * frequency - math.floor(0.5 + t * frequency))) - 1,
        }
        return wave_functions[wave_type](t)
    
    def apply_envelope(self, sample: float, t: float, duration: float) -> float:
        attack = int(0.01 * SAMPLE_RATE)
        release = int(0.1 * SAMPLE_RATE)
        current_sample = int(t * SAMPLE_RATE)
        
        if current_sample < attack:
            envelope = current_sample / attack
        elif current_sample > (duration * SAMPLE_RATE - release):
            envelope = (duration * SAMPLE_RATE - current_sample) / release
        else:
            envelope = 1.0
        
        return sample * envelope * self.volume
    
    def generate_tone(self, frequency: float, duration: float = None, wave_type: WaveType = None) -> List[int]:
        duration = duration if duration is not None else self.duration
        wave_type = wave_type if wave_type is not None else self.current_wave
        samples = []
        
        num_samples = int(SAMPLE_RATE * duration)
        for i in range(num_samples):
            t = i / SAMPLE_RATE
            sample = self.generate_sample(frequency, t, wave_type)
            sample = self.apply_envelope(sample, t, duration)
            samples.append(int(sample * AMPLITUDE))
        
        return samples
    
    def generate_chord(self, notes: List[str], duration: float = None) -> List[int]:
        duration = duration if duration is not None else self.duration * len(notes)
        samples = []
        
        for note in notes:
            freq = NOTE_FREQUENCIES.get(note.upper(), 440)
            samples.extend(self.generate_tone(freq, duration / len(notes)))
        
        max_val = max(abs(s) for s in samples) if samples else 1
        return [int(s * AMPLITUDE / max_val) for s in samples]
    
    def save_wav(self, samples: List[int], filename: str):
        with wave.open(filename, 'w') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(SAMPLE_RATE)
            
            for sample in samples:
                wav_file.writeframes(struct.pack('<h', sample))
        
        print(f"  Saved: {filename}")
        return filename
    
    def play_note(self, note: str):
        freq = NOTE_FREQUENCIES.get(note.upper(), 440)
        return self.generate_tone(freq)
    
    def hello_sound(self) -> List[int]:
        print("\n🎵 SynthWiz says HELLO! 🎵\n")
        samples = []
        
        melody = [
            ('C4', 0.2), ('E4', 0.2), ('G4', 0.2), ('C5', 0.4),
            ('G4', 0.2), ('E4', 0.2), ('C4', 0.4),
        ]
        
        for note, dur in melody:
            freq = NOTE_FREQUENCIES.get(note, 440)
            samples.extend(self.generate_tone(freq, dur))
        
        return samples
    
    def generate_sweep(self, start_freq: float, end_freq: float, duration: float = 1.0) -> List[int]:
        samples = []
        num_samples = int(SAMPLE_RATE * duration)
        
        for i in range(num_samples):
            t = i / SAMPLE_RATE
            progress = i / num_samples
            freq = start_freq + (end_freq - start_freq) * progress
            sample = self.generate_sample(freq, t, self.current_wave)
            sample = self.apply_envelope(sample, t, duration)
            samples.append(int(sample * AMPLITUDE))
        
        return samples
    
    def generate_drum(self, drum_type: str = 'kick') -> List[int]:
        samples = []
        duration = 0.3
        
        if drum_type == 'kick':
            for i in range(int(SAMPLE_RATE * duration)):
                t = i / SAMPLE_RATE
                freq = 150 * math.exp(-t * 20)
                sample = math.sin(2 * math.pi * freq * t) * math.exp(-t * 10)
                samples.append(int(sample * AMPLITUDE))
        
        elif drum_type == 'snare':
            for i in range(int(SAMPLE_RATE * duration)):
                t = i / SAMPLE_RATE
                noise = (hash(str(i)) % 1000 - 500) / 500
                tone = math.sin(2 * math.pi * 200 * t)
                sample = (noise * 0.6 + tone * 0.4) * math.exp(-t * 15)
                samples.append(int(sample * AMPLITUDE))
        
        return samples
    
    def generate_bell(self, note: str = 'C4') -> List[int]:
        freq = NOTE_FREQUENCIES.get(note.upper(), 440)
        samples = []
        duration = 2.0
        
        for i in range(int(SAMPLE_RATE * duration)):
            t = i / SAMPLE_RATE
            sample = (
                math.sin(2 * math.pi * freq * t) * 1.0 +
                math.sin(2 * math.pi * freq * 2 * t) * 0.5 +
                math.sin(2 * math.pi * freq * 3 * t) * 0.25
            ) * math.exp(-t * 2)
            samples.append(int(sample * AMPLITUDE * 0.5))
        
        return samples

def rainbow_text(text: str) -> str:
    colors = ['\033[91m', '\033[93m', '\033[92m', '\033[96m', '\033[94m', '\033[95m']
    reset = '\033[0m'
    result = ''
    for i, char in enumerate(text):
        result += colors[i % len(colors)] + char
    return result + reset

def show_banner():
    banner = r"""
     _______  _______  _______  _______  _______ 
    |       ||       ||       ||       ||       |
    |  _____||   _   ||  _____||  _____||  _____|
    | |_____ |  | |  || |_____ | |_____ | |_____ 
    |_____  ||  |_|  ||_____  ||_____  ||_____  |
     _____| ||       | _____| ||     | | _____| |
    |_______||_______||_______||_______||_______|
    
              🎹  Terminal Synthesizer  🎹
    """
    print(rainbow_text(banner))
    print("\n  Generate waves, play melodies, create sound effects!")
    print("  Type 'help' for commands, 'quit' to exit.\n")

def main():
    synth = SynthWiz()
    show_banner()
    
    samples = synth.hello_sound()
    synth.save_wav(samples, "synthwiz_hello.wav")
    print("  ▶️  Play with: open synthwiz_hello.wav\n")
    
    print("Commands:")
    print("  play <note>    - Play a note (C4, D4, E4, ...)")
    print("  wave <type>    - Set wave type (sine, square, sawtooth, triangle)")
    print("  chord <notes>  - Play chord (e.g., 'C4 E4 G4')")
    print("  sweep          - Generate frequency sweep")
    print("  drum <type>    - Generate drum (kick, snare)")
    print("  bell <note>    - Generate bell sound")
    print("  save <file>    - Save last sound to file")
    print("  help           - Show this help")
    print("  quit           - Exit\n")
    
    last_samples = samples
    
    while True:
        try:
            user_input = input("\033[92mSynthWiz\033[0m> ").strip()
            
            if not user_input:
                continue
                
            parts = user_input.split()
            cmd = parts[0].lower()
            
            if cmd == 'quit' or cmd == 'exit':
                print("\n🎶 Thanks for using SynthWiz! Bye! 🎶\n")
                break
                
            elif cmd == 'help':
                print("\nCommands:")
                print("  play <note>    - Play a note (C4, D4, E4, ...)")
                print("  wave <type>    - Set wave type (sine, square, sawtooth, triangle)")
                print("  chord <notes>  - Play chord (e.g., 'C4 E4 G4')")
                print("  sweep          - Generate frequency sweep")
                print("  drum <type>    - Generate drum (kick, snare)")
                print("  bell <note>    - Generate bell sound")
                print("  save <file>    - Save last sound to file")
                print("  help           - Show this help")
                print("  quit           - Exit\n")
                
            elif cmd == 'play':
                if len(parts) > 1:
                    note = parts[1].upper()
                    last_samples = synth.play_note(note)
                    print(f"  ▶️  Playing {note} ({NOTE_FREQUENCIES.get(note, 440)} Hz)")
                else:
                    print("  Usage: play <note>")
                    
            elif cmd == 'wave':
                if len(parts) > 1:
                    try:
                        synth.current_wave = WaveType(parts[1].lower())
                        print(f"  Wave type set to: {synth.current_wave.value}")
                    except ValueError:
                        print(f"  Unknown wave type. Use: sine, square, sawtooth, triangle")
                else:
                    print(f"  Current wave: {synth.current_wave.value}")
                    
            elif cmd == 'chord':
                if len(parts) > 1:
                    notes = [n.upper() for n in parts[1:]]
                    last_samples = synth.generate_chord(notes)
                    print(f"  ▶️  Playing chord: {' '.join(notes)}")
                else:
                    print("  Usage: chord <note1> <note2> ...")
                    
            elif cmd == 'sweep':
                last_samples = synth.generate_sweep(200, 2000, 1.0)
                print("  ▶️  Generating frequency sweep (200Hz -> 2000Hz)")
                
            elif cmd == 'drum':
                drum_type = parts[1] if len(parts) > 1 else 'kick'
                last_samples = synth.generate_drum(drum_type)
                print(f"  ▶️  Generating {drum_type} drum")
                
            elif cmd == 'bell':
                note = parts[1].upper() if len(parts) > 1 else 'C4'
                last_samples = synth.generate_bell(note)
                print(f"  ▶️  Generating bell: {note}")
                
            elif cmd == 'save':
                if len(parts) > 1:
                    synth.save_wav(last_samples, parts[1])
                else:
                    print("  Usage: save <filename>")
                    
            else:
                print(f"  Unknown command: {cmd}. Type 'help' for available commands.")
                
        except KeyboardInterrupt:
            print("\n\n🎶 Use 'quit' to exit! 🎶\n")
        except Exception as e:
            print(f"  Error: {e}")

if __name__ == "__main__":
    main()
