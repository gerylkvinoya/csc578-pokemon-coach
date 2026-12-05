# csc578-pokemon-coach
Final project that displays a proof of concept of using generative AI as a pokemon competitive coach.

# Tested System Specs
NVIDIA GeForce RTX 4070 Laptop GPU (8GB VRAM)
Ubuntu 24.04
Python 3.12
Node.js 22

# Running (After Setup)
## Virtual Environment Activation
```
source .venv/bin/activate
```
## Start Server
```
cd pokemon-showdown
node pokemon-showdown start --no-security
```
## Play Game (Another terminal)
```
python3 play.py
```
Enter a number to make a move, or enter 'forfeit' to end game.
Spectate at the link provided when running the script.

# Project Setup
## Virtual Environment
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Showdown Server (ensure nodejs is installed)
```
git clone https://github.com/smogon/pokemon-showdown.git
cd pokemon-showdown
npm install
cp config/config-example.js config/config.js
```

## Groq gpt-oss
Get a free API key at https://console.groq.com, then create a `.env` file in the project folder:
```
echo GROQ_API_KEY=your_key_here > .env
```
Test it:
```
python3 test_llm.py
```
This first test with ollama local was really slow, moving over to using gpt-oss via Groq

## Text-to-voice (Piper)
```
sudo apt install -y pulseaudio-utils
python -m piper.download_voices en_US-lessac-medium
python test_voice.py
paplay test.wav
```
Setup may vary based on OS
