import os, json

LOGS_DIR = "../data/logs"
FRAMES_DIR = "../data/frames"
OUTPUT_FILE = "../data/maze_visual_dataset.jsonl"

QUESTION_TEMPLATES = [
    "What is the current position of the bot?",
    "Which cells around the bot are blocked by walls?",
    "Which cells around the bot are free to move?",
    "Where is the exit located?", 
    "How many steps is the bot far from the exit?",
]

def generate_visual_dataset():
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    def cell_to_str(cell):
        """Convert a single (row,column) or [row,column] to '(row,column)' format."""
        if isinstance(cell, (list, tuple)) and len(cell) == 2:
            return f"({cell[0]},{cell[1]})"
        return "None"
 
    def cells_to_str(cells):
        """Convert a list of cells to '(r1,c1),(r2,c2),...' string without spaces."""
        output = [cell_to_str(c) for c in cells]
        return ",".join(output) if output else "None"

    """   
    def cells_to_str(cells):
        output = []
        for cell in cells:
            # handle lists or tuples from JSON
            if isinstance(cell, (list, tuple)) and len(cell) == 2:
                output.append(f"{cell[0]},{cell[1]}")
        return ", ".join(output)
    """

    with open(OUTPUT_FILE, "w") as out_f:
        for log_filename in os.listdir(LOGS_DIR):
            if not log_filename.endswith(".json"):
                continue

            log_path = os.path.join(LOGS_DIR, log_filename)
            with open(log_path) as f:
                log_data = json.load(f)

            timestamp = log_data["game_id"]
            steps = log_data["steps"]

            for step_data in steps:
                step_num = step_data["step"]
                image_file = f"{timestamp}_step{step_num:03d}.png"
                image_path = os.path.join(FRAMES_DIR, image_file)

                if not os.path.exists(image_path):
                    print(f":::: Frame missing: {image_file}")
                    continue

                bot_pos = step_data.get("bot_pos", (0,0))
                dangerous_cells = step_data.get("dangerous_dirs", [])
                safe_cells = step_data.get("safe_dirs", [])
                exit_pos = step_data.get("exit_pos", (0,0))
                steps_to_exit = step_data.get("steps_to_exit", -1)

        



                rows = [
                    (QUESTION_TEMPLATES[0], cell_to_str(bot_pos)),  # Current bot position
                    (QUESTION_TEMPLATES[1], cells_to_str(dangerous_cells)),
                    (QUESTION_TEMPLATES[2], cells_to_str(safe_cells)),
                    (QUESTION_TEMPLATES[3], cell_to_str(exit_pos)),  # Exit position
                    (QUESTION_TEMPLATES[4], str(steps_to_exit)),
                ]

                for question, answer in rows:
                    out_f.write(json.dumps({
                        "image_path": image_path,
                        "question": question,
                        "answer": answer
                    }) + "\n")

    print(f"::: JSONL created at {OUTPUT_FILE}::::")


if __name__ == "__main__":
    generate_visual_dataset()
