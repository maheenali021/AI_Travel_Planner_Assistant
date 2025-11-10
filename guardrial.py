from agents import Agent,Runner, GuardrailFunctionOutput, RunContextWrapper, output_guardrail
import agents
from openai import BaseModel
from config import run_config

class Turiest_friendly_saftey(BaseModel):
    destination_saftey: str
    
class Budget_limit_user(BaseModel):
    budget_limit: str
    total_estimation_cost: str
    
#destination_guardrial
guardrial_agent=Agent(
    name= "Destination saftey guardrial",
    instructions="Guardrial: Ensure the destination suggested is tourist-friendly & safe",
    output_type=Turiest_friendly_saftey
)     


@output_guardrail
async def destination_safty_guardrial(  
    ctx: RunContextWrapper, agent: Agent, output:Turiest_friendly_saftey
) -> GuardrailFunctionOutput:
    result = await Runner.run(guardrial_agent, output.destination_saftey, context=ctx.context, run_config=run_config)

    return GuardrailFunctionOutput(
        output_info=result.final_output,
        tripwire_triggered=result.final_output.destination_safty,
    )
    
#budget_limit_guardrial
guardrial_agent_one=Agent(
    name="Budget limit guardrial",
    instructions="  Guardrail: Ensure Budget Agent flags plans exceeding user's budget.",
    output_type=Budget_limit_user
)
    
@output_guardrail
async def budget_limit_guardrial(
    ctx:RunContextWrapper, agent:Agent,output:Budget_limit_user
        )->GuardrailFunctionOutput:
            result= await Runner.run(guardrial_agent_one,output.budget_limit, context=ctx.context,run_config=run_config)
            return GuardrailFunctionOutput(
                output_info=result.final_output,
                tripwire_triggered=result.final_output.total_estimation_cost > result.final_output.budget_limit,
            )   