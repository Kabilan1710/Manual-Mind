from __future__ import annotations


class WorkflowReasoner:
    def probable_causes(self, problem_type: str) -> list[str]:
        return {
            "power_issue": ["Power source unavailable", "Safety interlock active", "Startup sequence incomplete"],
            "connectivity_issue": ["Network pairing incomplete", "Signal unavailable", "Configuration mismatch"],
            "error_code_issue": ["Device-reported fault condition", "Required maintenance pending", "Component-specific fault"],
            "general_fault": ["Operating condition outside specification", "Setup or maintenance issue"],
        }.get(problem_type, ["More diagnostic detail is needed"])

    def next_step(self, problem_type: str, turn_count: int) -> str | None:
        steps = {
            "power_issue": [
                "Confirm the main power source and any interlock switch positions.",
                "Check whether the manual requires holding the power control for several seconds.",
                "Inspect for any fault indicator or error code before retrying startup.",
            ],
            "connectivity_issue": [
                "Confirm the device is in pairing or configuration mode.",
                "Verify the network or host settings match the manual's required values.",
                "Retry the connection sequence from the first documented step.",
            ],
            "error_code_issue": [
                "Capture the exact displayed error code and any adjacent warning text.",
                "Check the manual's troubleshooting or error-code section for the listed corrective action.",
                "Perform only the next documented corrective step, then reassess the fault state.",
            ],
        }
        sequence = steps.get(problem_type, [])
        return sequence[min(turn_count, len(sequence) - 1)] if sequence else None

