# Emotion-Preserving Real-Time Speech Translation

## System Architecture Diagram
![System Architecture](dfdSpeech.png)

## Emotion-Influenced Prosody Control Pipeline
![Emotion Influence Flow](EmotionInfluencedProsodyControlPipeline.png)

## Emotion Preservation: Before vs After Comparison
![Before vs After](EmotionPreservationBeforevsAfterComparison.png)

Emotion-Preserving Real-Time Speech Translation
Overview

This project presents a real-time speech-to-speech translation system that preserves emotional intent and speaking style across languages. While existing translation systems focus primarily on textual accuracy, they often fail to retain the emotional tone of the speaker, leading to flat and unnatural translated speech. This loss of emotional context can cause misunderstandings, particularly in sensitive or high-impact communication scenarios.

Our system addresses this limitation by detecting emotional cues directly from the speech signal and incorporating them into the speech synthesis process. By analyzing both emotion category and emotion intensity, the system dynamically controls prosodic elements such as pitch, speaking rate, and energy. As a result, the translated output speech conveys not only the correct meaning but also the speaker’s emotional expression, creating a more human-like and effective communication experience.

Key Features

Real-Time Speech-to-Speech Translation
Converts spoken input in one language directly into expressive spoken output in another language with low latency.

Emotion and Intensity Detection
Identifies emotional state (e.g., happy, sad, angry, neutral) and predicts emotion intensity on a continuous scale.

Prosody-Aware Speech Synthesis
Emotion actively influences pitch, speed, and energy during text-to-speech generation.

Multilingual and Code-Mixed Support
Supports multiple languages and handles code-mixed speech commonly used in real-world conversations.

Noise-Robust Processing
Designed to function reliably in noisy environments using emotion confidence smoothing techniques.

CPU-Only, Low-Latency Inference
Optimized for execution on CPU-only systems with end-to-end latency below 2.5 seconds.

How the System Works

Speech Input
User speech is captured through a microphone or uploaded audio file.

Audio Feature Extraction
Acoustic features such as MFCCs, pitch variation, energy levels, and temporal patterns are extracted from the raw speech signal.

Emotion Recognition and Intensity Estimation
A fine-tuned machine learning model predicts both the emotion category and the corresponding intensity.

Speech Recognition and Translation
The speech content is transcribed and translated into the target language using a multilingual translation pipeline.

Prosody Mapping
Detected emotion and intensity values are mapped to prosodic parameters that control pitch, speed, and energy.

Emotion-Preserving Speech Synthesis
The translated text is synthesized into expressive speech that preserves emotional intent and speaking style.

System Design Highlights

Emotion detection is language-independent as it relies on acoustic features rather than textual content.

Prosody control uses continuous emotion intensity, enabling smooth transitions between emotional states.

Modular architecture ensures scalability and real-time performance.

Centralized emotion modeling maintains consistency across different languages and speakers.

Technologies Used

Python

Speech Processing Models for feature extraction

Machine Learning Models for emotion classification and regression

Multilingual Speech Recognition and Translation Models

Prosody-Controlled Text-to-Speech Synthesis

Applications

Healthcare and Telemedicine
Enables healthcare professionals to detect emotional distress in patients speaking different languages.

Customer Support and Call Centers
Preserves urgency, frustration, or satisfaction in translated customer interactions.

Online Education and Global Classrooms
Maintains instructor enthusiasm and student engagement across language barriers.

Diplomacy and Public Communication
Reduces emotional misinterpretation in international discussions and speeches.

Performance Considerations

End-to-end latency maintained under 2.5 seconds

Supports 30–60 seconds of continuous speech

Optimized for CPU-only environments

Designed for real-time captioning and emotion visualization

Future Enhancements

Expansion to additional emotion categories and speaking styles

Improved speaker identity preservation through voice cloning

Deployment on mobile and edge devices

Enhanced noise adaptation for highly dynamic environments

Conclusion

This project demonstrates that effective communication across languages requires more than accurate translation—it requires preserving how something is said, not just what is said. By integrating emotion detection, intensity modeling, and prosody-aware synthesis into a real-time pipeline, this system offers a more natural and emotionally expressive approach to speech translation.