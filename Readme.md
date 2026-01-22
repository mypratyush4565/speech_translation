# Emotion-Preserving Real-Time Speech Translation

## System Architecture Diagram
![System Architecture](dfdSpeech.png)

## Emotion-Influenced Prosody Control Pipeline
![Emotion Influence Flow](EmotionInfluencedProsodyControlPipeline.png)

## Emotion Preservation: Before vs After Comparison
![Before vs After](EmotionPreservationBeforevsAfterComparison.png)


## Overview
This project focuses on real-time speech-to-speech translation while preserving emotional intent and speaking style.
Unlike traditional translators that lose emotional cues, our system detects emotion and intensity from audio
and actively controls prosody during speech synthesis.

## Key Features
- Real-time speech translation
- Emotion and intensity detection
- Prosody-aware speech synthesis
- Multilingual support
- Noise-robust processing
- CPU-only, low-latency inference

## How It Works
1. User speech is captured as audio input
2. Audio features are extracted for emotion analysis
3. Emotion and intensity are detected
4. Prosody parameters (pitch, speed, energy) are controlled
5. Emotion-aware translated speech is generated

## Technologies Used
- Python
- Speech Processing Models
- Machine Learning (Emotion Classification & Regression)
- Text-to-Speech Synthesis

## Applications
- Healthcare & telemedicine
- Customer support
- Online education
- Diplomacy
