import asyncio
from datetime import datetime
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.models.groq import GroqModel

class SvmAlert(BaseModel):
    equipment_id: str
    anomaly_class: str
    confidence: float = Field(ge=0.0, le=1.0)

class SpecialistResult(BaseModel):
    agent: str
    status: str
    findings: dict | None = None
    error: str | None = None

class MaintenanceDirective(BaseModel):
    failure_mode: str
    confirmed: bool
    confidence: float
    recommended_action: str
    evidence: list[str]
    disagreements: list[str]

model = GroqModel("llama-3.1-8b-versatile")

signal_agent = Agent(model, output_type=dict, system_prompt="You are a helpful assistant that can analyze signals and provide a maintenance directive. Return the response in JSON format.")
historian_agent = Agent(model, output_type=dict, system_prompt="You are a helpful assistant that can analyze historical data and provide a maintenance directive. Return the response in JSON format.")
logistics_agent = Agent(model, output_type=dict, system_prompt="You are a helpful assistant that can analyze logistics and provide a maintenance directive. Return the response in JSON format.")

supervisor_agent = Agent(
    model,
    output_type=MaintenanceDirective,
    system_prompt=(
        "Synthesize specialist findings into one maintenance directive. "
        "Never invent findings for timed-out specialists. "
        "IMMEDIATE_SHUTDOWN only if signal confidence > 0.85 and class is critical."
    ),
)
 
async def run_one(name: str, agent: Agent, prompt: str, timeout: float = 10.0) -> SpecialistResult:
    try:
        result = await asyncio.wait_for(agent.run(prompt), timeout=timeout)
        return SpecialistResult(agent=name, status="ok", findings=result.output)
    except asyncio.TimeoutError:
        return SpecialistResult(agent=name, status="timeout", error=f"Timed out after {timeout}s")
    except Exception as e:
        return SpecialistResult(agent=name, status="error", error=str(e))

async def run_supervisor(alert: SvmAlert) -> MaintenanceDirective:
    prompt = f"Alert: {alert.model_dump_json(indent=2)}"
    
    signal, historian, logistics = await asyncio.gather(
        run_one("signal", signal_agent, prompt),
        run_one("historian", historian_agent, prompt),
        run_one("logistics", logistics_agent, prompt),
    )
    
    synth = await supervisor_agent.run(
        f"Alert: {alert.model_dump_json(indent=2)}\n"
        f"Specialists: {[signal.model_dump(), historian.model_dump(), logistics.model_dump()]}"
    )

    return synth.output

async def main():
    alert = SvmAlert(equipment_id="MP-A-01", anomaly_class="bearing_pitting", confidence=0.93)
    directive = await run_supervisor(alert)
    print(directive)

asyncio.run(main())