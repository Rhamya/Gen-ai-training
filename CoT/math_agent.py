import os
from openai import OpenAI
from pydantic import BaseModel, Field
from typing import List

# Setup OpenAI Client
# Ensure you have OPENAI_API_KEY set in your environment variables
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# ----------------------------------------------------
# 1. Pydantic Models for Structured Output (CoT)
# ----------------------------------------------------
class MathStep(BaseModel):
    step_number: int = Field(description="The sequential number of this reasoning step.")
    reasoning: str = Field(description="The logical reasoning for this step.")
    calculation: str = Field(description="Explicit calculation performed in this step.")

class MathSolution(BaseModel):
    extracted_variables: str = Field(description="Summary of variables and facts given in the problem.")
    chain_of_thought: List[MathStep] = Field(description="Step-by-step breakdown of the logic and math.")
    self_validation: str = Field(description="Check if the final result satisfies the original constraints.")
    final_answer: str = Field(description="The final exact answer.")

# ----------------------------------------------------
# 2. Main CoT Math Solver Function
# ----------------------------------------------------
def solve_math_problem(problem: str) -> MathSolution:
    """
    Solves a multi-step math problem using an explicit Chain-of-Thought (CoT) prompting structure.
    """
    
    system_prompt = """You are an expert mathematician and AI reasoning engine.
Your goal is to solve complex multi-step math problems using meticulous Chain-of-Thought reasoning.

Rules for your reasoning:
1. First, extract the known variables and facts explicitly.
2. Formulate your steps strictly.
3. Every single intermediate step MUST feature explicit arithmetic or algebraic calculation. Do not combine multiple calculation jumps in a single step.
4. Before proposing a final answer, validate your logic by cross-referencing your result with the initial constraints.
5. Provide absolute accuracy. If the problem entails algebra or word problems, frame equations clearly."""

    print(f"Solving: {problem}\n---\nThinking...")
    
    # We use chat.completions.parse which requires models supporting structured outputs
    # gpt-4o-2024-08-06 or newer support this natively.
    response = client.beta.chat.completions.parse(
        model="gpt-4o", 
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": problem}
        ],
        response_format=MathSolution
    )
    
    return response.choices[0].message.parsed

# ----------------------------------------------------
# 3. Example Execution
# ----------------------------------------------------
if __name__ == "__main__":
    example_problem = "A farmer has chickens and cows. There are 35 heads and 110 legs in total. How many chickens and how many cows are there?"
    
    try:
        solution = solve_math_problem(example_problem)
        print("\n=== EXTRACTED VARIABLES ===")
        print(solution.extracted_variables)
        
        print("\n=== CHAIN OF THOUGHT ===")
        for step in solution.chain_of_thought:
            print(f"Step {step.step_number}: {step.reasoning}")
            print(f"Calculation: {step.calculation}\n")
            
        print("=== SELF VALIDATION ===")
        print(solution.self_validation)
        
        print("\n=== FINAL ANSWER ===")
        print(solution.final_answer)

    except Exception as e:
        print(f"An error occurred: {e}")
