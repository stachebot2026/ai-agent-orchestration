#!/usr/bin/env python3
"""
Agent Command Integration
Makes task board commands available to all agents and main session
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from task_board import (
    project_create, project_show, task_add, task_update, task_comment, 
    board
)
from orchestrate import orchestrate_request

def handle_project_command(args: str) -> str:
    """Handle /project commands"""
    parts = args.strip().split()
    
    if not parts:
        return "Usage: /project [create|show] <project-id> [title]"
    
    action = parts[0]
    
    if action == "create" and len(parts) >= 3:
        project_id = parts[1] 
        title = " ".join(parts[2:])
        return project_create(project_id, title)
    
    elif action == "show" and len(parts) >= 2:
        project_id = parts[1]
        return project_show(project_id)
    
    elif action == "list":
        projects = board.list_projects()
        if projects:
            result = "📋 **Active Projects:**\n"
            for project_id in projects:
                project = board.load_project(project_id)
                if project:
                    summary = board.get_project_summary(project_id)
                    progress = summary.get('progress_percent', 0)
                    cost = summary.get('actual_cost', 0)
                    result += f"  • **{project.title}** ({project_id}) - {progress:.0f}% complete"
                    if cost > 0:
                        result += f" - ${cost:.2f}"
                    result += "\n"
            return result
        else:
            return "No projects found. Create one with: /project create <id> <title>"
    
    else:
        return "Usage: /project [create|show|list] [args...]"

def handle_task_command(args: str) -> str:
    """Handle /task commands"""
    parts = args.strip().split()
    
    if not parts:
        return "Usage: /task [add|update|comment] <args...>"
    
    action = parts[0]
    
    if action == "add" and len(parts) >= 3:
        # /task add <project-id> <title> [--assignee agent] [--depends TASK-001] [--priority high] [--cost 1.5] [--desc "description"]
        project_id = parts[1]
        title_parts = []
        
        # Parse arguments
        assignee = None
        depends = None
        priority = "medium"
        cost = 0.0
        description = ""
        
        i = 2
        while i < len(parts):
            if parts[i].startswith("--"):
                flag = parts[i][2:]
                if i + 1 < len(parts) and not parts[i + 1].startswith("--"):
                    value = parts[i + 1]
                    if flag == "assignee":
                        assignee = value
                    elif flag == "depends":
                        depends = value
                    elif flag == "priority":
                        priority = value
                    elif flag == "cost":
                        cost = float(value)
                    elif flag == "desc":
                        description = value
                    i += 2
                else:
                    i += 1
            else:
                title_parts.append(parts[i])
                i += 1
        
        title = " ".join(title_parts)
        return task_add(project_id, title, description, assignee, depends, priority, cost)
    
    elif action == "update" and len(parts) >= 2:
        # /task update <task-id> [--project project-id] [--status done] [--assignee agent] [--cost 1.5] [--comment "message"]
        task_id = parts[1]
        
        # Try to find project (look in current project or search all)
        project_id = None
        status = None
        assignee = None
        cost = None
        comment = None
        author = "user"
        
        i = 2
        while i < len(parts):
            if parts[i].startswith("--"):
                flag = parts[i][2:]
                if i + 1 < len(parts) and not parts[i + 1].startswith("--"):
                    value = parts[i + 1]
                    if flag == "project":
                        project_id = value
                    elif flag == "status":
                        status = value
                    elif flag == "assignee":
                        assignee = value
                    elif flag == "cost":
                        cost = float(value)
                    elif flag == "comment":
                        comment = value
                    elif flag == "author":
                        author = value
                    i += 2
                else:
                    i += 1
            else:
                i += 1
        
        # Find project if not specified
        if not project_id:
            for pid in board.list_projects():
                project = board.load_project(pid)
                if project and task_id in project.tasks:
                    project_id = pid
                    break
        
        if not project_id:
            return f"❌ Could not find task {task_id}. Specify --project <project-id>"
        
        return task_update(project_id, task_id, status, assignee, cost, comment, author)
    
    elif action == "comment" and len(parts) >= 3:
        # /task comment <task-id> <message> [--project project-id] [--author agent-name]
        task_id = parts[1]
        
        # Find project
        project_id = None
        author = "user"
        message_parts = []
        
        i = 2
        while i < len(parts):
            if parts[i].startswith("--"):
                flag = parts[i][2:]
                if i + 1 < len(parts) and not parts[i + 1].startswith("--"):
                    value = parts[i + 1]
                    if flag == "project":
                        project_id = value
                    elif flag == "author":
                        author = value
                    i += 2
                else:
                    i += 1
            else:
                message_parts.append(parts[i])
                i += 1
        
        message = " ".join(message_parts)
        
        # Find project if not specified
        if not project_id:
            for pid in board.list_projects():
                project = board.load_project(pid)
                if project and task_id in project.tasks:
                    project_id = pid
                    break
        
        if not project_id:
            return f"❌ Could not find task {task_id}. Specify --project <project-id>"
        
        return task_comment(project_id, task_id, message, author)
    
    else:
        return """Usage:
/task add <project-id> <title> [--assignee agent] [--depends TASK-001] [--priority high] [--cost 1.5] [--desc "description"]  
/task update <task-id> [--project project-id] [--status status] [--assignee agent] [--cost 1.5] [--comment "message"] [--author agent-name]
/task comment <task-id> <message> [--project project-id] [--author agent-name]"""

def handle_board_command(args: str) -> str:
    """Handle /board commands"""
    parts = args.strip().split() if args.strip() else []
    
    if not parts or (parts[0] == "show" and len(parts) == 1):
        # Show current/recent project
        projects = board.list_projects()
        if projects:
            # Show most recently modified project
            latest_project = None
            latest_time = ""
            for pid in projects:
                project = board.load_project(pid)
                if project and project.updated > latest_time:
                    latest_time = project.updated
                    latest_project = pid
            
            if latest_project:
                return project_show(latest_project)
        
        return "No active projects. Start one by saying 'Build a...' or use /project create"
    
    elif parts[0] == "show" and len(parts) >= 2:
        project_id = parts[1]
        return project_show(project_id)
    
    elif parts[0] == "list":
        return handle_project_command("list")
    
    else:
        return "Usage: /board [show] [project-id] | /board list"

def handle_orchestrate_command(args: str) -> str:
    """Handle /orchestrate commands"""
    if not args.strip():
        return "Usage: /orchestrate <project description>"
    
    return orchestrate_request(args)

# Main integration function
def process_user_input(user_input: str) -> str:
    """Process user input and route to appropriate handler"""
    user_input = user_input.strip()
    
    # Handle explicit commands first
    if user_input.startswith("/project"):
        return handle_project_command(user_input[9:])
    elif user_input.startswith("/task"):
        return handle_task_command(user_input[6:])
    elif user_input.startswith("/board"):
        return handle_board_command(user_input[7:])
    elif user_input.startswith("/orchestrate"):
        return handle_orchestrate_command(user_input[13:])
    
    # Auto-orchestration: check if this looks like a project request
    orchestration_result = orchestrate_request(user_input)
    if orchestration_result:
        return orchestration_result
    
    # Not a project request - return None to let normal chat handle it
    return None

if __name__ == "__main__":
    # Test the command system
    test_commands = [
        "Build a weather app with location search",
        "/project list",
        "/board show weather-app-with-location-search", 
        "/task add weather-app-with-location-search 'Add dark mode' --assignee coder --priority low",
        "/task comment TASK-001 'Starting architecture work' --author architect",
        "/task update TASK-001 --status in_progress --comment 'Architecture 50% complete'",
        "What's my project status?"
    ]
    
    for cmd in test_commands:
        print(f"\n{'='*60}")
        print(f"INPUT: {cmd}")
        print("="*60)
        result = process_user_input(cmd)
        if result:
            print(result)
        else:
            print("→ Would handle as normal chat")
        print()