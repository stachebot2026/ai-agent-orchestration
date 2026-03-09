#!/usr/bin/env python3
"""
Main Agent Orchestration Integration
This module is imported by the main agent to enable auto-orchestration
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agent_commands import process_user_input

def orchestrate_and_respond(user_input: str, sessions_spawn_func=None):
    """
    Process user input through orchestration system
    Returns: (orchestration_result, should_continue_with_normal_chat)
    """
    
    # Process through orchestration
    result = process_user_input(user_input)
    
    if result:
        # Orchestration handled the request
        return result, False
    else:
        # Let normal chat handling continue
        return None, True

def auto_spawn_ready_tasks(project_id: str, sessions_spawn_func):
    """
    Auto-spawn agents for ready tasks when sessions_spawn is available
    This would be called after creating a project
    """
    if not sessions_spawn_func:
        return "Note: sessions_spawn not available for auto-spawning"
    
    from orchestrate import orchestrator
    ready_tasks = orchestrator.get_next_ready_tasks(project_id)
    
    spawned = []
    for task in ready_tasks:
        if task.assignee:
            try:
                # This would actually spawn the agent
                spawn_result = sessions_spawn_func(
                    task=f"Work on {task.title} in project {project_id}. Use /task update {task.id} to report progress.",
                    agentId=task.assignee,
                    model="anthropic/claude-sonnet-4-20250514" if task.assignee != "architect" else "anthropic/claude-opus-4-5",
                    label=f"{project_id}-{task.id}",
                    cleanup="keep"
                )
                spawned.append(f"✅ Spawned {task.assignee} for {task.id}")
            except Exception as e:
                spawned.append(f"❌ Failed to spawn {task.assignee}: {e}")
    
    return "\n".join(spawned) if spawned else "No ready tasks to spawn"

# Test function
if __name__ == "__main__":
    test_input = "Build a weather app with authentication"
    result, should_continue = orchestrate_and_respond(test_input)
    
    if result:
        print("🎯 ORCHESTRATION RESULT:")
        print(result)
    else:
        print("→ Would continue with normal chat")