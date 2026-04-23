# 🌿 SerenitAI — Mental Health Support Chatbot

> **An AI-powered, empathetic mental wellness companion** fine-tuned on the
> EmpatheticDialogues dataset using Hugging Face Transformers.

---

## ⚠️ Important Disclaimer

This chatbot provides **emotional support only**. It is **not** a substitute for
professional mental health care, diagnosis, or treatment. If you are in crisis,
please contact a professional helpline immediately:

- 🌍 **Befrienders Worldwide**: https://www.befrienders.org
- 🇺🇸 **Crisis Text Line (US)**: Text HOME to 741741
- 🇬🇧 **Samaritans (UK)**: 116 123

---

## 📂 Project Structure

```
mental_health_chatbot/
├── app.py                      # Main Streamlit application
│
├── model/
│   ├── train.py                # Fine-tuning script (Trainer API)
│   ├── inference.py            # Model loading + text generation
│   ├── preprocess.py           # Dataset preprocessing pipeline
│   └── fine_tuned_model/       # Created after training
│
├── chatbot/
│   ├── __init__.py
│   ├── prompt_engine.py        # Empathy-focused prompt construction
│   └── safety_filter.py        # Crisis/medical safety layer
│
├── ui/
│   ├── ui_design.py            # Streamlit component functions
│   └── styles.css              # Custom dark-mode chat UI
│
├── config/
│   └── settings.py             # Centralised configuration
│
├── utils/
│   └── helpers.py              # Sanitisation, timestamps, logging
│
├── requirements.txt
└── README.md
```

---

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.10 (recommended via Conda)
- Git
- 8 GB+ RAM (16 GB recommended for training)
- CUDA GPU optional (CPU training supported, but slow)

### 1. Clone / Unzip the project

```bash
unzip mental_health_chatbot.zip
cd mental_health_chatbot
```

### 2. Create Conda environment

```bash
conda create -n serenityai python=3.10 -y
conda activate serenityai
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> For GPU acceleration (CUDA 12.x):
> ```bash
> pip install torch --index-url https://download.pytorch.org/whl/cu121
> ```

---

## 🚀 Training the Model

Training downloads EmpatheticDialogues automatically and fine-tunes DistilGPT-2.

```bash
# Basic (5,000 training samples, 3 epochs — ~30 min on CPU)
python model/train.py

# Custom parameters
python model/train.py --model distilgpt2 --epochs 5 --batch_size 8 --max_train 10000

# Full dataset (slow — use GPU)
python model/train.py --max_train 0
```

The fine-tuned model is saved to `model/fine_tuned_model/`.

**Training arguments:**

| Argument     | Default     | Description                         |
|--------------|-------------|-------------------------------------|
| `--model`    | distilgpt2  | HuggingFace base model name         |
| `--epochs`   | 3           | Number of training epochs           |
| `--batch_size` | 4         | Per-device training batch size      |
| `--lr`       | 5e-5        | Learning rate                       |
| `--max_train`| 5000        | Max training samples (0 = all)      |
| `--output_dir` | model/fine_tuned_model | Save path               |

---

## 💬 Running the Streamlit App

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**.

> **Note**: If training hasn't been run yet, the app automatically falls back to
> the base DistilGPT-2 model so you can test the UI immediately.

---

## 🧪 Testing Inference Directly

```bash
python model/inference.py
```

---

## 📦 Zipping the Project

```bash
zip -r mental_health_chatbot.zip mental_health_chatbot/
```

To exclude the large model weights (share code only):

```bash
zip -r mental_health_chatbot_code.zip mental_health_chatbot/ \
    --exclude "mental_health_chatbot/model/fine_tuned_model/*"
```

---

## 🔒 Safety Features

| Feature | Implementation |
|---|---|
| Crisis detection | Keyword regex → `SafetyFilter.check()` |
| Medical boundary | Keyword regex → boundary response |
| Post-generation check | `SafetyFilter.post_check()` applied to all model output |
| Input sanitisation | `utils/helpers.sanitise_input()` |
| No diagnosis | System prompt + training objective |

---

## 🏗️ Architecture Overview

```
User Input
    │
    ▼
SafetyFilter.check()     ← Crisis/medical keyword detection
    │
    ├─ FLAGGED ──────────→ Safe override response
    │
    └─ SAFE ─────────────→ PromptEngine.build()
                                │
                                ▼
                        InferenceEngine.generate()
                                │
                                ▼
                        SafetyFilter.post_check()
                                │
                                ▼
                          Streamlit UI render
```

---

## 📊 Model Details

| Property | Value |
|---|---|
| Base model | DistilGPT-2 (82M params) |
| Dataset | EmpatheticDialogues (Facebook AI) |
| Training framework | Hugging Face Trainer API |
| Fine-tuning objective | Causal language modeling |
| Max context length | 384 tokens |

---

## 🤝 Contributing

Pull requests welcome. Please ensure:
- All safety filter tests pass
- No medical/diagnostic content is generated
- Crisis responses always include professional resource links

---

## 📄 License

MIT License. See LICENSE for details.

---

*Built with 💚 using Hugging Face Transformers, Streamlit, and the EmpatheticDialogues dataset.*
