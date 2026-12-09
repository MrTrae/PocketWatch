# Local Study Bank Generator

This script turns local study material into the `study_bank.json` format used by your three games.

## What it does

- reads study material from a `.txt` file or pasted terminal input
- sends the material to the OpenAI Responses API
- asks for your standardized `study_bank.json` structure
- validates the generated JSON locally
- saves the result as `study_bank.json`

## Requirements

Install the official OpenAI Python SDK:

```bash
pip install openai
```

Set your API key as an environment variable:

```bash
export OPENAI_API_KEY="your_api_key_here"
```

## Basic usage

Generate from a text file:

```bash
python3 generate_study_bank.py --input-file chapter1.txt
```

Generate from pasted text:

```bash
python3 generate_study_bank.py --paste
```

Generate with custom metadata:

```bash
python3 generate_study_bank.py   --input-file chapter1.txt   --output study_bank.json   --title "Networking Chapter 1"   --subject "Computer Networking"   --source "Chapter 1 Notes"   --questions 10
```

## Suggested workflow

1. Start with `.txt` study material.
2. Generate `study_bank.json`.
3. Move that file into your game folder.
4. Run `main_platform.py`.

## Next upgrade ideas

- PDF ingestion
- DOCX ingestion
- web upload interface
- question count by difficulty
- subject-specific prompt tuning
