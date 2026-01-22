# Emotion-Preserving Real-Time Speech Translation

## System Architecture Diagram
![System Architecture](dfdSpeech.png)

## Emotion-Influenced Prosody Control Pipeline
![Emotion Influence Flow](EmotionInfluencedProsodyControlPipeline.png)

## Emotion Preservation: Before vs After Comparison
![Before vs After](EmotionPreservationBeforevsAfterComparison.png)

# Emotion-Preserving Real-Time Speech Translation

## System Architecture Diagram
![System Architecture](dfdSpeech.png)

## Emotion-Influenced Prosody Control Pipeline
![Emotion Influence Flow](EmotionInfluencedProsodyControlPipeline.png)

## Emotion Preservation: Before vs After Comparison
![Before vs After](EmotionPreservationBeforevsAfterComparison.png)

---

## Overview

This project presents a **real-time speech-to-speech translation system** that preserves **emotional intent and speaking style across languages**. Traditional speech translation systems primarily focus on textual accuracy, often resulting in flat and emotionally neutral output. Such loss of emotional context can cause misunderstandings, especially in sensitive or high-impact communication scenarios.

Our system addresses this limitation by **detecting emotional cues directly from the speech signal** and incorporating them into the speech synthesis process. By analyzing both **emotion category** and **emotion intensity**, the system dynamically controls prosodic elements such as **pitch, speaking rate, and energy**. As a result, the translated speech conveys not only the correct meaning but also the **speaker’s emotional expression**, enabling more natural and human-like communication.

---

## Key Features

- **Real-Time Speech-to-Speech Translation**  
  Converts spoken input in one language directly into expressive spoken output in another language.

- **Emotion and Intensity Detection**  
  Identifies emotional state (e.g., happy, sad, angry, neutral) and predicts emotion intensity on a continuous scale.

- **Prosody-Aware Speech Synthesis**  
  Emotion directly influences pitch, speed, and energy during speech generation.

- **Multilingual and Code-Mixed Support**  
  Supports multiple languages and handles code-mixed speech commonly used in real-world conversations.

- **Noise-Robust Processing**  
  Maintains stable emotion detection and translation performance in noisy environments.

- **CPU-Only, Low-Latency Inference**  
  Optimized to run efficiently on CPU-only systems with end-to-end latency below 2.5 seconds.

---

## How It Works

1. **Speech Input**  
   User speech is captured through a microphone or uploaded audio input.

2. **Audio Feature Extraction**  
   Acoustic features such as MFCCs, pitch variation, energy levels, and temporal patterns are extracted from the raw speech signal.

3. **Emotion Recognition and Intensity Estimation**  
   A machine learning model predicts both the emotion category and corresponding emotion intensity.

4. **Speech Recognition and Translation**  
   The speech content is transcribed and translated into the target language using a multilingual translation pipeline.

5. **Prosody Control Mapping**  
   Detected emotion and intensity values are mapped to prosodic parameters that control pitch, speed, and energy.

6. **Emotion-Preserving Speech Synthesis**  
   The translated text is synthesized into expressive speech that preserves emotional intent and speaking style.

---

## System Design Highlights

- Emotion detection is **language-independent**, relying on acoustic features rather than textual content.
- Prosody control is **continuous**, allowing smooth emotional transitions.
- Modular pipeline architecture ensures real-time performance and scalability.
- Centralized emotion modeling maintains consistent emotional expression across languages.

---

## Technologies Used

- **Python**
- **Speech Processing Models**
- **Machine Learning Models** for emotion classification and regression
- **Multilingual Speech Recognition and Translation Models**
- **Prosody-Controlled Text-to-Speech Synthesis**

---

## Applications

- **Healthcare & Telemedicine**  
  Helps healthcare professionals detect emotional distress in patients speaking different languages.

- **Customer Support & Call Centers**  
  Preserves urgency, frustration, or satisfaction in translated customer interactions.

- **Online Education & Global Classrooms**  
  Maintains instructor engagement and emotional tone across language barriers.

- **Diplomacy & Public Communication**  
  Reduces emotional misinterpretation in multilingual discussions.

---

## Performance Considerations

- End-to-end latency maintained under **2.5 seconds**
- Supports **30–60 seconds of continuous speech**
- Designed for **CPU-only environments**
- Real-time captioning and emotion visualization support

---

## Future Enhancements

- Support for additional emotions and speaking styles
- Improved speaker identity preservation through voice cloning
- Deployment on mobile and edge devices
- Advanced noise adaptation techniques

---

## Conclusion

This project demonstrates that effective communication across languages requires more than accurate translation. By preserving emotional intent through emotion detection and prosody-aware speech synthesis, the system delivers a more expressive, natural, and human-centric translation experience.
