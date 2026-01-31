import csv
import os


class OutputGeneratorAgent:
    """
    Agent 7: Writes final results into output.csv
    """

    def __init__(self, output_path="outputs/output.csv"):
        self.output_path = output_path

        # Ensure output directory exists
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)

    def run(self, results: list[dict]):
        """
        results: list of dicts with keys
        - code_id
        - bug_line
        - explanation
        """

        with open(self.output_path, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            #Header must match evaluation format
            writer.writerow([
                "ID",
                "Bug Line",
                "Explanation"
            ])

            # Sort by Code ID for consistency
            for item in sorted(results, key=lambda x: x["code_id"]):
                writer.writerow([
                    item["code_id"],
                    item["bug_line"],
                    item["explanation"]
                ])

        return self.output_path
