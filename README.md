# Health Voice Bot

A real-time AI health assistant that listens to your voice and answers health and wellness questions.

## Install Dependencies
```bash
pip install livekit-agents livekit-plugins-deepgram livekit-plugins-silero livekit-plugins-openai
```

## Environment Variables
Create a `.env` file and add:
```
LIVEKIT_URL=
LIVEKIT_API_KEY=
LIVEKIT_API_SECRET=
GROQ_API_KEY=
DEEPGRAM_API_KEY=
```

## Run
```bash
python agent.py dev
```
