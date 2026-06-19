import json
from dataclasses import dataclass, asdict
from typing import List


@dataclass
class LabeledExample:
    input: str
    reasoning: str
    answer: str


@dataclass
class PromptTemplate:
    system_prompt: str
    few_shot_examples: List[LabeledExample]
    user_template: str


class CoTPromptAssembler:
    """
    Assembles a few-shot Chain-of-Thought prompt template following the
    system-prompt scaffold pattern: invariants in system, variables in user.
    Uses Q/Reasoning/Answer style for each example (few-shot CoT technique).
    """

    def __init__(self, task_description: str, examples: List[LabeledExample]):
        self.task_description = task_description
        self.examples = examples

    def build_system_prompt(self) -> str:
        lines = [
            f"You are a helpful assistant. {self.task_description}",
            "",
            "Rules:",
            "- Always show your reasoning before giving the final answer.",
            "- Be concise and accurate.",
            "",
            "FORMAT: Respond using exactly the structure shown in the examples below:",
            "Reasoning: <step-by-step reasoning trace>",
            "Answer: <final answer>",
        ]
        return "\n".join(lines)

    def build_user_template(self) -> str:
        return "Q: {input}\nReasoning:"

    def assemble(self) -> PromptTemplate:
        system_prompt = self.build_system_prompt()
        user_template = self.build_user_template()
        return PromptTemplate(
            system_prompt=system_prompt,
            few_shot_examples=self.examples,
            user_template=user_template,
        )


class PromptValidator:
    """
    Validates a PromptTemplate against few-shot CoT quality constraints:
    - Minimum 3 examples
    - All examples have non-empty reasoning traces
    - System prompt contains a FORMAT: marker
    """

    MIN_EXAMPLES = 3
    FORMAT_MARKER = "FORMAT:"

    def validate(self, template: PromptTemplate) -> dict:
        errors = []

        # Constraint 1: minimum example count
        if len(template.few_shot_examples) < self.MIN_EXAMPLES:
            errors.append(
                f"Insufficient examples: got {len(template.few_shot_examples)}, "
                f"need at least {self.MIN_EXAMPLES}."
            )

        # Constraint 2: all examples must have non-empty reasoning traces
        for i, ex in enumerate(template.few_shot_examples):
            if not ex.reasoning.strip():
                errors.append(
                    f"Example {i} has an empty reasoning trace."
                )

        # Constraint 3: format marker must be present in system prompt
        if self.FORMAT_MARKER not in template.system_prompt:
            errors.append(
                f"System prompt is missing the required format marker '{self.FORMAT_MARKER}'."
            )

        return {"passed": len(errors) == 0, "errors": errors}


def render_txt(template: PromptTemplate) -> str:
    """
    Renders the prompt template as a human-readable text file.
    Follows the Q/Reasoning/Answer few-shot CoT style.
    """
    lines = []
    lines.append("## System Prompt")
    lines.append(template.system_prompt)
    lines.append("")
    lines.append("## Few-Shot Examples")
    for i, ex in enumerate(template.few_shot_examples, 1):
        lines.append(f"### Example {i}")
        lines.append(f"Q: {ex.input}")
        lines.append(f"Reasoning: {ex.reasoning}")
        lines.append(f"Answer: {ex.answer}")
        lines.append("")
    lines.append("## User Template")
    lines.append(template.user_template)
    lines.append("")
    return "\n".join(lines)


def serialize_json(template: PromptTemplate, validated: bool) -> dict:
    return {
        "system_prompt": template.system_prompt,
        "few_shot_examples": [asdict(ex) for ex in template.few_shot_examples],
        "user_template": template.user_template,
        "metadata": {
            "example_count": len(template.few_shot_examples),
            "validated": validated,
        },
    }


def main():
    # --- Valid scenario: exactly 3 examples, all with reasoning ---
    valid_examples = [
        LabeledExample(
            input="What is 15% of 200?",
            reasoning="15% means 15 per 100. So 15/100 * 200 = 0.15 * 200 = 30.",
            answer="30",
        ),
        LabeledExample(
            input="If a train travels 60 mph for 2.5 hours, how far does it go?",
            reasoning="Distance = speed * time. 60 mph * 2.5 hours = 150 miles.",
            answer="150 miles",
        ),
        LabeledExample(
            input="A rectangle has length 8 and width 5. What is its area?",
            reasoning="Area of rectangle = length * width = 8 * 5 = 40.",
            answer="40",
        ),
    ]
    valid_task = "Solve math word problems step by step."
    valid_assembler = CoTPromptAssembler(valid_task, valid_examples)
    valid_template = valid_assembler.assemble()

    # --- Invalid scenario: only 2 examples, one with empty reasoning ---
    invalid_examples = [
        LabeledExample(
            input="What is 2 + 2?",
            reasoning="",  # empty reasoning trace — violates constraint
            answer="4",
        ),
        LabeledExample(
            input="What is 3 * 3?",
            reasoning="Multiply 3 by 3.",
            answer="9",
        ),
        # Only 2 examples — violates minimum count constraint
    ]
    # Manually build an invalid template (bypass assembler to force violations)
    invalid_template = PromptTemplate(
        system_prompt="You are a math assistant.",  # no FORMAT: marker
        few_shot_examples=invalid_examples,
        user_template="Q: {input}\nReasoning:",
    )

    # --- Validate both ---
    validator = PromptValidator()
    valid_result = validator.validate(valid_template)
    invalid_result = validator.validate(invalid_template)

    # --- Write prompt_template.json (valid scenario) ---
    json_data = serialize_json(valid_template, validated=valid_result["passed"])
    with open("prompt_template.json", "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=2)

    # --- Write prompt_template.txt (valid scenario) ---
    txt_content = render_txt(valid_template)
    with open("prompt_template.txt", "w", encoding="utf-8") as f:
        f.write(txt_content)

    # --- Write validation_report.json ---
    report = {
        "valid_scenario": valid_result,
        "invalid_scenario": invalid_result,
    }
    with open("validation_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("Files written: prompt_template.json, prompt_template.txt, validation_report.json")
    print(f"Valid scenario passed: {valid_result['passed']}")
    print(f"Invalid scenario passed: {invalid_result['passed']}, errors: {invalid_result['errors']}")


if __name__ == "__main__":
    main()
