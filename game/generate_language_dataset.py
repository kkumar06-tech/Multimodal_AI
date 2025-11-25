import os
import json
import random
from pathlib import Path
from maze import Maze

LOGS_DIR = "../data/logs"
FRAMES_DIR = "../data/frames"
DATASET_DIR = "../data/maze_dataset"  # Individual game files


def generate_language_dataset(maze, bot_position, current_game_id):
    """Generate individual JSONL files per game"""
    os.makedirs(DATASET_DIR, exist_ok=True)
    
    game_count = 0
    total_samples = 0
    
    for log_filename in os.listdir(LOGS_DIR):
        if not log_filename.endswith(".json"):
            continue

        log_path = os.path.join(LOGS_DIR, log_filename)
        with open(log_path, encoding="utf-8") as f:
            log_data = json.load(f)
        
        timestamp = log_data["game_id"]

        if current_game_id and timestamp != current_game_id:
            continue
        

        exit_pos = maze.get_end_point()
        steps = log_data["steps"]

        
        # Create output file for THIS game
        game_output_file = os.path.join(DATASET_DIR, f"game_{timestamp}.jsonl")
        game_samples = 0
        
        with open(game_output_file, "w", encoding="utf-8") as out_f:
            for step_data in steps:
                step_num = step_data["step"]
                image_file = f"{timestamp}_step{step_num:03d}.png"
                image_path = os.path.join(FRAMES_DIR, image_file)

                if not os.path.exists(image_path):
                    continue

                bot_pos = tuple(step_data.get("bot_pos", (0, 0)))
                move = step_data.get("move")
                #closer = step_data.get("closer_to_exit")
                steps_left = step_data.get("steps_to_exit")
                optimal_move = step_data.get("optimal_move")
                at_exit = (bot_pos == exit_pos)
                safe_dirs = step_data.get("safe_dirs", [])
                string_grid = maze.get_current_state()
                old_distance = abs((exit_pos[0] - bot_position[0]) + (exit_pos[1] - bot_position[1]))
                
                # Build description
                desc_parts = []
                if len(safe_dirs) > 2:
                    desc_parts.append("Bot is at a Junction.")

             
                for dir in safe_dirs:
                    dy, dx = dir[0], dir[1]
                    ey, ex = exit_pos[0], exit_pos[1]
                    distance = abs((ey - dy) + (ex - dx))
                    desc_parts.append(f"If the Bot moves to {dir}, the distance to exit changes to {distance}.")

                desc = " ".join(desc_parts)

                new_distance = abs((ey - bot_pos[0]) + (ex - bot_pos[1]))
                closer = new_distance < old_distance
                old_distance = new_distance
                
                if not at_exit:
                    state_answer = (
                        "'·' -> Traversable Path\n"
                        "'⯀' -> Wall\n"
                        "'-' -> Traversable Path already traversed by the Bot\n"
                        "'B' -> Current Position of Bot\n"
                        "'G' -> Exit\n\n"
                        f"{string_grid}\n\n"
                        f"The Bot is currently at {bot_pos}. Exit is at {exit_pos}, "
                        f"{steps_left} steps away from current position. "
                        f"Available moves: {safe_dirs}. {desc}"
                    )
                    
                    question_answer_pairs = [
                        ("What is the current state of the game?", state_answer),
                        ("What is the optimal move?",
                         f"The most efficient move for this step is '{optimal_move}', "
                         f"which {'will lead the Bot closer and to the exit.' if closer else 'takes the bot away from the Exit for now. This path may seem a detour, but has an opening ahead that will get the Bot closer to the Exit in the long-term and ultimately to the it. Other options will get it closer to the Exit in short-term but not to it.'}"),
                        ("How many steps remain to reach the exit?",
                         f"The bot is {steps_left} steps away from the exit at {exit_pos}."),
                    ]
                else:
                    question_answer_pairs = [
                        ("Has the bot reached the exit?",
                         f"Yes, the bot has successfully reached the exit at {exit_pos}. "
                         f"The maze is now complete."),
                        ("What strategy was used to solve the maze?",
                         f"The bot followed optimal movement decisions using BFS pathfinding, "
                         f"avoiding walls and Deadends. It actively chose the path that would take it to the Exit, even if it meant covering longer distances in short-term."),
                        ("How efficient was the path?",
                         f"The bot reached the exit in {step_num} steps following the "
                         f"optimal shortest path."),
                    ]

                # Write Q/A pairs for this step
                for question, answer in question_answer_pairs:
                    entry = {
                        "game_id": timestamp,
                        "step_num": step_num,
                        "image_path": image_path,
                        "question": question,
                        "answer": answer
                    }
                    out_f.write(json.dumps(entry, ensure_ascii=False) + "\n")
                    game_samples += 1

        game_count += 1
        total_samples += game_samples   























"""


import os, json, math
from maze import Maze

LOGS_DIR = "../data/logs"
FRAMES_DIR = "../data/frames"
OUTPUT_FILE = "../data/maze_language_dataset.jsonl"


def generate_language_dataset(maze, bot_position):
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out_f:
        for log_filename in os.listdir(LOGS_DIR):
            if not log_filename.endswith(".json"):
                continue

            log_path = os.path.join(LOGS_DIR, log_filename)
            with open(log_path, encoding="utf-8") as f:
                log_data = json.load(f)
            
            timestamp = log_data["game_id"]
            exit_pos = maze.get_end_point()
            steps = log_data["steps"]
            previous_bot_pos = ()
            old_distance = abs((exit_pos[0] - bot_position[0]) + (exit_pos[1] - bot_position[1]))
            for step_data in steps:
                step_num = step_data["step"]
                image_file = f"{timestamp}_step{step_num:03d}.png"
                image_path = os.path.join(FRAMES_DIR, image_file)

                if not os.path.exists(image_path):
                    continue

                bot_pos = bot_position
                move = step_data.get("move")
                steps_left = step_data.get("steps_to_exit")
                #closer = step_data.get("closer_to_exit") commented out because bfs is always true, instead added Manhatten distance below
                optimal_move = step_data.get("optimal_move")
                at_exit = (bot_pos == exit_pos)
                safe_dirs = step_data.get("safe_dirs", [])
                string_grid = maze.get_current_state()
                previous_bot_pos = tuple(step_data.get("bot_pos", (0, 0)))
                
                # Build description
                desc_parts = []
                if len(safe_dirs) > 2:
                    desc_parts.append("Bot is at a Junction.")

                for dir in safe_dirs:
                    dy, dx = dir[0], dir[1]
                    ey, ex = exit_pos[0], exit_pos[1]
                    distance = abs((ey - dy) + (ex - dx)) # <- Here
                    desc_parts.append(f"If the Bot moves to {dir}, the distance to exit changes to {distance}.")

                desc = " ".join(desc_parts)
                new_distance = abs((ey - bot_pos[0]) + (ex - bot_pos[1]))
                closer = new_distance < old_distance
                old_distance = new_distance
                # Build answers with proper newlines
                if not at_exit:
                    state_answer = (
                        "'·' -> Traversable Path\n"
                        "'⯀' -> Wall\n"
                        "'○' -> Traversable Path already traversed by the Bot\n"
                        "'B' -> Current Position of Bot\n"
                        "'G' -> Exit\n"
                        "'X' -> Bot at Exit\n\n"
                        f"{string_grid}\n\n"
                        f"The Bot is currently at {bot_pos}. Exit is at {exit_pos}, "
                        f"{steps_left} steps away from current position. "
                        f"Available moves: {safe_dirs}. {desc}"
                    )
                    
                    optimal_answer = (
                        f"The most efficient move for this step is '{optimal_move}', "
                        f"which {'will lead the Bot closer and to the exit.' if closer else 'takes the bot away from the Exit for now. This path may seem a detour, but has an opening ahead that will get the Bot closer to the Exit in the long-term and ultimately to the it. Other options will get it closer to the Exit in short-term but not to it.'}"
                    )
                    
                    closer_answer = (
                        f"The bot is {'getting closer' if closer else 'not moving closer'} "
                        f"to the exit based on its latest action."
                    )
                    
                    question_answer_pairs = [
                        ("What is the current state of the game?", state_answer),
                        ("What is the optimal move?", optimal_answer),
                        ("Is the bot getting closer to the exit?", closer_answer),
                    ]
                else:
                    question_answer_pairs = [
                        ("Has the bot reached the exit?",
                         f"Yes, the bot has successfully reached the exit at {exit_pos}. "
                         f"The maze is now complete."),
                        ("What strategy was used to solve the maze?",
                         f"The bot followed optimal movement decisions, avoiding dangerous "
                         f"directions and steadily progressing toward the exit."),
                        ("How efficient was the path?",
                         f"The bot reached the exit in {step_num} steps. The route was "
                         f"efficient and avoided major dead ends."),
                        ("What can improve future performance?",
                         f"Future runs could enhance early pathfinding, avoiding unnecessary "
                         f"exploration and focusing on high-reward routes.")
                    ]

                for question, answer in question_answer_pairs:
                    entry = {
                        "image_path": image_path,
                        "question": question,
                        "answer": answer
                    }
                    out_f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    print(f"Language dataset created at {OUTPUT_FILE}")
    verify_dataset(OUTPUT_FILE)

# Utility function to verify the dataset
def verify_dataset(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            first_line = f.readline()
            data = json.loads(first_line)
        print("Sample Answer:")
        print(data["answer"])
        """