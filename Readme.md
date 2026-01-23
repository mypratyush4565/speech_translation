## 1. System Architecture Diagram
![System Architecture](dfdSpeech.png)

## 2. Emotion-Influenced Prosody Control Pipeline
![Emotion Influence Flow](EmotionInfluencedProsodyControlPipeline.png)

## 3. Emotion Preservation: Before vs After Comparison
![Before vs After](EmotionPreservationBeforevsAfterComparison.png)

## 4. Emotion Recognition & Response Visualization
![Emotion Recognition](ER.png)


---

## Overview

This project implements a **real-time speech-to-speech translation system** that preserves **emotional intent, intensity, and speaking style** across languages. While most existing translation systems prioritize linguistic correctness, they often discard emotional information present in speech, resulting in monotone and unnatural translated output.

Our approach treats emotion as a **first-class signal** rather than a post-processing attribute. Emotional cues are extracted directly from the speech signal and used to actively control speech prosody during synthesis. By combining **emotion classification**, **emotion intensity estimation**, and **prosody-aware synthesis**, the system delivers translations that sound more **human, expressive, and contextually accurate**.

---

## Motivation

Human communication is deeply emotional. In scenarios such as healthcare consultations, customer support calls, or international diplomacy, emotional tone can significantly impact understanding and trust. Losing emotional intent during translation may lead to misinterpretation, frustration, or incorrect responses.

This project was motivated by the need for:
- Emotion-aware communication across language barriers
- Natural and expressive translated speech
- Practical real-time performance on limited hardware

---

## Key Features

- **Real-Time Speech-to-Speech Translation**  
  End-to-end speech translation with minimal latency.

- **Emotion Classification & Intensity Estimation**  
  Detects discrete emotion classes and continuous emotion intensity values.

- **Prosody-Aware Text-to-Speech Synthesis**  
  Emotion directly influences pitch, speed, and energy during speech generation.

- **Multilingual & Code-Mixed Support**  
  Handles multilingual inputs and common real-world code-mixed speech patterns.

- **Noise-Robust Processing**  
  Maintains emotion stability in noisy environments through confidence smoothing.

- **CPU-Only Deployment**  
  Designed to run efficiently without GPU acceleration.

---

## Detailed Workflow

1. **Audio Input Acquisition**  
   Speech is captured through a microphone or provided as an audio file.

2. **Acoustic Feature Extraction**  
   Features such as MFCCs, pitch contours, energy envelopes, and temporal dynamics are extracted.

3. **Emotion Recognition**  
   A machine learning model classifies the speaker’s emotional state based on acoustic patterns.

4. **Emotion Intensity Prediction**  
   A regression model estimates the strength of the detected emotion on a continuous scale.

5. **Speech Recognition & Translation**  
   Speech is transcribed and translated into the target language using a multilingual pipeline.

6. **Prosody Control Mapping**  
   Emotion and intensity values are mapped to pitch, speed, and energy parameters.

7. **Emotion-Preserving Speech Synthesis**  
   The translated text is synthesized into expressive speech with preserved emotional cues.

---

## System Design Highlights

- **Language-Independent Emotion Detection**  
  Emotion is inferred from acoustic features, enabling consistent behavior across languages.

- **Continuous Prosody Control**  
  Emotion intensity allows smooth modulation rather than abrupt emotional shifts.

- **Modular Architecture**  
  Individual components can be upgraded independently without affecting the entire pipeline.

- **Real-Time Optimization**  
  Pipeline optimized for low latency and continuous speech input.

---

## Evaluation Strategy

The system was evaluated based on:

- **Emotion Classification Accuracy**
- **Emotion Intensity Mean Absolute Error (MAE)**
- **End-to-End Latency**
- **Perceptual Quality of Synthesized Speech**
- **Before vs After Emotional Expressiveness**

Qualitative listening tests demonstrate significant improvement in emotional expressiveness compared to standard translation pipelines.

---

## Performance Characteristics

- **Latency:** < 2.5 seconds
- **Continuous Speech Support:** 30–60 seconds
- **Hardware Requirement:** CPU-only
- **Robustness:** Stable performance under moderate background noise

---

## Technologies Used

- **Python**
- **Speech Feature Extraction Libraries**
- **Machine Learning Models** for classification and regression
- **Multilingual Speech Recognition & Translation Models**
- **Prosody-Controlled Text-to-Speech Engines**

---

## Use Cases

- **Healthcare & Telemedicine**  
  Preserves emotional distress, empathy, and urgency in patient communication.

- **Customer Support & Call Centers**  
  Helps agents understand emotional state across languages.

- **Education & Online Learning**  
  Maintains enthusiasm and engagement of instructors.

- **Diplomacy & Global Communication**  
  Reduces emotional misinterpretation in multilingual discourse.

---

## Limitations

- Emotion recognition accuracy may degrade in extremely noisy environments
- Speaker identity preservation is limited without voice cloning
- Evaluation is partially subjective due to perceptual quality assessment

---

## Future Work

- Support for additional emotional dimensions
- Improved speaker identity and voice cloning
- Edge and mobile deployment
- Adaptive emotion smoothing for long conversations
- User-controlled emotion intensity scaling

---


```bash
git clone https://github.com/your-repo/speech_translation.git
cd speech_translation
pip install -r requirements.txt
python app.py
