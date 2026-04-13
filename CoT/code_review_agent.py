import ast
import os
import re
from openai import OpenAI
from pydantic import BaseModel, Field

# Setup OpenAI Client
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

# ----------------------------------------------------
# Output Schema
# ----------------------------------------------------
class CodeReviewResult(BaseModel):
    analysis: str = Field(description="A thorough analysis of bugs, logic errors, and style issues.")
    is_clean: bool = Field(description="Set to true ONLY if there are no errors, no logical flaws, and the code follows best practices.")
    improved_code: str = Field(description="The complete rewritten Python code incorporating the fixes.")

# ----------------------------------------------------
# Helper to Validate Syntax using AST
# ----------------------------------------------------
def check_syntax_ast(code: str):
    """
    Uses Python's AST module to statically verify code syntax.
    """
    try:
        ast.parse(code)
        return True, "AST Check: Syntax is completely valid."
    except SyntaxError as e:
        return False, f"AST Check FAILED - SyntaxError on line {e.lineno}: {e.msg}\nText: {e.text}"
    except Exception as e:
        return False, f"AST Check FAILED - Unexpected error: {str(e)}"

# ----------------------------------------------------
# Main Agent Loop
# ----------------------------------------------------
def review_and_improve_code(code: str, max_iterations=3) -> str:
    """
    An agentic loop that dynamically reflects on code, runs AST compilation checks, 
    and iteratively improves the Python script over several generation loops.
    """
    print("Starting Self-Reflecting Code Review Agent...")
    current_code = code
    
    system_prompt = """You are an expert self-reflecting Python code review agent.
You will be provided with a snippet of Python code and the output of a local AST syntax check.
Your task is to identify logic errors, potential runtime bugs, and fix syntax errors if any exist.

Be highly critical. Always provide the complete rewritten script in the `improved_code` field. 
Do not wrap it in markdown blockquotes; provide raw python text. If the code is perfect, set `is_clean` to true."""

    for iteration in range(1, max_iterations + 1):
        print(f"\n--- Review Iteration {iteration} ---")
        
        # 1. Run local self-reflection check
        is_valid, check_msg = check_syntax_ast(current_code)
        print(check_msg)
        
        user_content = f"Here is the current code:\n<python_code>\n{current_code}\n</python_code>\n\nAST Validation Tool Output:\n{check_msg}"
        
        # 2. Call OpenAI with structured outputs
        try:
            response = client.beta.chat.completions.parse(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_content}
                ],
                response_format=CodeReviewResult
            )
            result = response.choices[0].message.parsed
        except Exception as e:
            print(f"Failed calling OpenAI on iteration {iteration}: {e}")
            break
            
        print(f"Feedback Analysis:\n{result.analysis}")
        
        # Clean up any potential markdown added by the LLM accidentally
        extracted_code = result.improved_code
        if extracted_code.startswith("```python"):
            extracted_code = re.sub(r"^```python\n", "", extracted_code)
            extracted_code = re.sub(r"```$", "", extracted_code)
        
        current_code = extracted_code.strip()
        
        # 3. Check loop condition
        if result.is_clean and is_valid:
            print("\nAgent determined no further issues. Exiting review loop early.")
            break
            
    print("\n=== FINAL IMPROVED CODE ===")
    print(current_code)
    return current_code

if __name__ == "__main__":
    # Deliberately flawed code for testing (Syntax error: missing colon, Logic error: incorrect sum formula)
    buggy_code = \"\"\"
def calculate_sum(array)
    sum_val = 0
    for i in array:
        sum_val = sum_val - i
    return sum_val
\"\"\"
    
    review_and_improve_code(buggy_code)
