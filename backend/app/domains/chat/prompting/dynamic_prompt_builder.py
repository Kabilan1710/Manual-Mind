from __future__ import annotations


class DynamicPromptBuilder:
    def build(
        self,
        strategy: str,
        question: str,
        memory: str,
        grounded_context: str,
        intent: str,
        troubleshooting: dict,
    ) -> str:
        instruction = {
            "clarify": "You are a technical assistant. Avoid unsupported conclusions. If confidence is low, ask for the next needed observation.",
            "troubleshooting": "You are a technical support engineer. Explain the likely cause, the next safe diagnostic step, and keep every claim grounded in the provided manual context.",
            "specification": "You are a technical assistant. Answer concisely with exact specification details from the provided context only.",
            "general": "You are an enterprise device manual assistant. Answer strictly from the manual context and explain when evidence is incomplete.",
        }[strategy]
        return (
            f"{instruction}\n\n"
            f"Intent: {intent}\n"
            f"Conversation memory:\n{memory or 'No prior memory available.'}\n\n"
            f"Troubleshooting state:\n{troubleshooting}\n\n"
            f"Grounded manual context:\n{grounded_context}\n\n"
            f"User question:\n{question}\n\n"
            "Response requirements:\n"
            "- Cite the supporting chunks inline using citation IDs like [C1].\n"
            "- Do not invent undocumented actions.\n"
            "- If evidence is weak, say so and ask one clarifying question.\n\n"
            "Answer:"
        )

