# Third-party notices

The skill itself is under the MIT licence in [`../LICENSE`](../LICENSE). Licences below were checked at their sources in December 2026.

## Adapted in this repository

| Project | Author (copyright line) | Licence | What was used |
|---|---|---|---|
| [interview-prep-skill](https://github.com/Mvcoladello/interview-prep-skill) | Copyright (c) 2026 Marcos Coladello | MIT ([copy](interview-prep-skill.LICENSE)) | Ideas and text on how to run the interview, evidence-based scoring, common mistakes of Portuguese speakers |
| [Oral-English-Practice](https://github.com/XcutingUnicorn235/Oral-English-Practice) | Copyright (c) 2026 XcutingUnicorn235 <lrh235711@163.com> | MIT ([copy](Oral-English-Practice.LICENSE)) | Ideas and text on the correction model (gentle during the talk, complete at the end) and progress tracking |

**CEFR.** The level descriptions in `references/assessment.md` are paraphrased from the Council of Europe's [Table 3 (CEFR 3.3): qualitative aspects of spoken language use](https://www.coe.int/en/web/common-european-framework-reference-languages/table-3-cefr-3.3-common-reference-levels-qualitative-aspects-of-spoken-language-use). © Council of Europe. This project is not affiliated with or endorsed by the Council of Europe, and its levels are not a certificate.

## Not distributed here: downloaded on your request

Nothing below is in this repository. It is downloaded only if you turn pronunciation evaluation on, and each item keeps its own licence.

| Component | Licence | Notes |
|---|---|---|
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | MIT, Copyright (c) 2023 SYSTRAN | Runs the speech model |
| [CTranslate2](https://github.com/OpenNMT/CTranslate2) | MIT, Copyright (c) 2018- SYSTRAN, 2019- The OpenNMT Authors | Inference engine |
| [huggingface_hub](https://github.com/huggingface/huggingface_hub) | Apache-2.0 | Downloads the model |
| [Whisper large-v3, converted by Systran](https://huggingface.co/Systran/faster-whisper-large-v3) | MIT (model card) | Original weights by OpenAI |
| [Distil-Whisper large-v3, converted by Systran](https://huggingface.co/Systran/faster-distil-whisper-large-v3) | MIT (model card) | Distilled by the Distil-Whisper project (Hugging Face) from OpenAI Whisper |
| [Whisper small.en, converted by Systran](https://huggingface.co/Systran/faster-whisper-small.en) | MIT (model card) | Original weights by OpenAI |
| [sounddevice](https://github.com/spatialaudio/python-sounddevice) | MIT, Copyright (c) 2015-2025 Matthias Geier | macOS and Linux only |
| [PortAudio](https://github.com/PortAudio/portaudio) | [PortAudio licence](https://github.com/PortAudio/portaudio/blob/master/LICENSE.txt) (MIT-style), Copyright (c) 1999-2006 Ross Bencina and Phil Burk | macOS and Linux only. Comes with sounddevice on macOS; on Linux you may need your system package |
| [nvidia-cublas-cu12](https://pypi.org/project/nvidia-cublas-cu12/), [nvidia-cudnn-cu12](https://pypi.org/project/nvidia-cudnn-cu12/) | **Proprietary NVIDIA licence** (not open source) | Only with an NVIDIA GPU. By installing them you accept NVIDIA's terms |

OpenAI publishes [Whisper's code and weights](https://github.com/openai/whisper) under the MIT licence; its Hugging Face model cards are labelled Apache-2.0.

`pip` also installs the dependencies of these packages (for example NumPy, PyAV with FFmpeg libraries, tokenizers, ONNX Runtime, tqdm), each under its own licence.
