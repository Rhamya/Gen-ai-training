# Multi-Step Math Problem Solver using Chain-of-Thought (CoT)

## Overview
Chain-of-Thought (CoT) reasoning is a paradigm that forces Large Language Models (LLMs) to unpack their reasoning into explicitly articulated steps rather than generating an immediate answer. For mathematical problem solving, LLMs inherently struggle with direct "one-shot" answers because math relies on precise sequential logic and state-tracking. 

By demanding intermediate calculations and logical breakdowns (e.g., extracting known variables, stating formulas being used, step-by-step arithmetic), CoT substantially reduces the likelihood of hallucinations or skipped operations, providing transparent, verifiable, and accurate final outputs.

## Approach
A highly reliable math solver architecture should enforce the following structured sequence:
1. **Input Phase:** Ingest the math problem (Arithmetic, Algebra, or Word Problem).
2. **Reasoning Phase (Decomposition):** Break the problem down into isolated sub-goals. What variables are given? What formula is needed?
3. **Execution Phase (Intermediate Steps):** Resolve each sub-goal sequentially. Do not perform two complex calculations in the same step.
4. **Self-Validation Phase:** Cross-reference the calculated outcome with the constraints provided in the input phase. Does the result logically make sense?
5. **Final Output Phase:** Output the exact final answer alongside the formatted trace.

## Prompt Design
The key to forcing optimal reasoning lies in combining a heavily constrained System Prompt with **Structured Outputs** (e.g., Pydantic schemas mapped to JSON). This strictly enforces the LLM to populate the reasoning trace *before* it gets the opportunity to populate the `final_answer` field.

**Prompting Directives:**
*   **Persona:** Act as a systematic mathematician.
*   **Step-by-Step Explicit Calculation:** Never jump to conclusions. Outline every arithmetic operation.
*   **Safeguard/Re-checking:** Conclude the CoT trace with a dedicated self-reflection step checking constraints.

## Implementation details 
The framework logic has been written to `math_agent.py` in your workspace. It uses `OpenAI` and `Pydantic` to enforce the mathematical CoT output schema. Additionally, an implementation for the requested **Self-Reflecting Code Review Agent** has been written to `code_review_agent.py`, utilizing `ast` validation combined with LLM iterative loops.

## Example Run
**Math Problem Input:**
> "Alice buys 3 apples for $1.50 each and 2 bananas for $0.80 each. She pays with a $10 bill. The store has a 5% discount on the total fruit cost before she pays. How much change does she receive?"

**Generated Chain of Thought:**
1. **Step 1 (Reasoning & Calculation):** Calculate the cost of the apples. 3 apples * $1.50 = $4.50.
2. **Step 2 (Reasoning & Calculation):** Calculate the cost of the bananas. 2 bananas * $0.80 = $1.60.
3. **Step 3 (Reasoning & Calculation):** Calculate the total cost before the discount. $4.50 + $1.60 = $6.10.
4. **Step 4 (Reasoning & Calculation):** Calculate the 5% discount on $6.10. $6.10 * 0.05 = $0.305.
5. **Step 5 (Reasoning & Calculation):** Deduct the discount to find final cost. $6.10 - $0.305 = $5.795.
6. **Step 6 (Reasoning & Validation):** Calculate change from $10 bill. $10.00 - $5.795 = $4.205.
7. **Validation:** The standard currency format requires rounding to nearest cent. Change is $4.21.

**Final Answer:**
$4.21
