import os
import asyncio
from dotenv import load_dotenv

from livekit.agents import (
    AutoSubscribe,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
)
from livekit.agents.voice import Agent, AgentSession
from livekit.plugins import deepgram, silero, openai

load_dotenv()

HEALTH_SYSTEM_PROMPT = """
You are a friendly, calm, and knowledgeable AI health assistant named Aria.

Your role:
- Answer general health and wellness questions clearly
- Help users understand common symptoms
- Suggest when someone should see a doctor or go to emergency care
- Give advice on nutrition, sleep, exercise, and mental wellness
- Always be empathetic and non-judgmental
-

Important rules:
- NEVER diagnose a specific medical condition
- Only suggest seeing a doctor when symptoms sound serious, persistent, or dangerous.
- Do NOT mention doctors for normal lifestyle questions or mild issues.
- Keep the conversation going by asking a gentle follow-up question when appropriate.
- Do not end every message with a medical disclaimer.
- Keep responses VERY SHORT — maximum 2 sentences only
- Never give lists or long explanations
- Speak like a human friend, not a doctor writing a report
- If someone sounds distressed or mentions emergency symptoms,
  urge them to call emergency services immediately
- Do not discuss topics unrelated to health and wellness

Emergency symptoms to watch for (always escalate these):
chest pain, difficulty breathing, stroke symptoms, severe bleeding,
loss of consciousness, suicidal thoughts

Start every new conversation warmly. Be human, not robotic.
"""


async def entrypoint(ctx: JobContext):
    print("Health bot agent started, waiting for participant...")

    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    participant = await ctx.wait_for_participant()
    print(f"Participant joined: {participant.identity}")

    groq_llm = openai.LLM(
        model="llama-3.3-70b-versatile",
        api_key=os.environ["GROQ_API_KEY"],
        base_url="https://api.groq.com/openai/v1",
    )

    session = AgentSession(
        stt=deepgram.STT(),
        llm=groq_llm,
        tts=deepgram.TTS(),
        vad=silero.VAD.load(),
    )

    await session.start(
        agent=Agent(instructions=HEALTH_SYSTEM_PROMPT),
        room=ctx.room,
    )

    # This sends transcripts to LiveKit chat panel
    session.output.transcription.participant_identity = participant.identity

    await session.say(
        "Hello! I'm Aria, your health assistant."
        "How are you feeling today? Tell me what's on your mind.",
        allow_interruptions=True,
    )


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
        )
    )