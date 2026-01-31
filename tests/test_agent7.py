from agents.agent7_output_generator import OutputGeneratorAgent

def main():
    agent7 = OutputGeneratorAgent()

    sample_results = [
        {
            "code_id": 16,
            "bug_line": 1,
            "explanation": "The issue is caused by an Incorrect API Mode Selection. The line `rdi.smartVec().vecEditMode(TA::VECD);` does not follow the expected behavior for mode for editing vectors at runtime. According to the documentation, When rdi.smartVec().label().copyLabel() is used, only the VTT mode can be used to edit vectors.. Correcting this usage will resolve the issue."
        }
    ]

    output_file = agent7.run(sample_results)
    print(f"Output written to: {output_file}")

if __name__ == "__main__":
    main()
