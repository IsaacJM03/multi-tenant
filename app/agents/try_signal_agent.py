import asyncio
from pydantic import BaseModel
from pydantic_ai import Agent, RunContext
from pydantic_ai.models.groq import GroqModel
from app.tools.timescale import query_timescale
from app.tools.fft import run_fft
from dotenv import load_dotenv
load_dotenv()

SYSTEM_PROMPT = "You are the Signal Specialist Agent for an offshore rig predictive maintenance system. You are responsible for analyzing vibration signals to identify potential equipment failures."

class SignalFindings(BaseModel):
    matched_defect: str
    signal_confidence: float
    dominant_peak_hz: float
    summary: str

model = GroqModel("llama-3.3-70b-versatile")

signal_agent = Agent(
    model=model,
    output_type=SignalFindings,
    system_prompt=SYSTEM_PROMPT,
)

@signal_agent.tool
async def tool_query_timescale(ctx: RunContext[None], equipment_id: str) -> dict:
    return query_timescale(equipment_id)

@signal_agent.tool
async def tool_run_fft(ctx: RunContext[None], equipment_id: str) -> dict:
    return run_fft(equipment_id)

async def main():
    result = await signal_agent.run("Analyze equipment MP-A-01 for bearing_pitting")
    print(result.output)
    print(result.output.summary)

if __name__ == "__main__":
    asyncio.run(main())