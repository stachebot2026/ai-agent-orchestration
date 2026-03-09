#!/usr/bin/env python3
"""
AI Agent Task Board System
Collaborative project management for AI agents
"""

import json
import os
import time
import re
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path

@dataclass
class Comment:
    author: str
    timestamp: str
    content: str
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
            
    @classmethod
    def create(cls, author: str, content: str):
        # Extract @mentions from content
        tags = re.findall(r'@([\w-]+)', content)
        return cls(
            author=author,
            timestamp=datetime.now(timezone.utc).isoformat(),
            content=content,
            tags=tags
        )

@dataclass
class Task:
    id: str
    title: str
    description: str
    status: str = "todo"  # todo, in_progress, done, blocked
    priority: str = "medium"  # low, medium, high, urgent
    assignee: str = None
    dependencies: List[str] = None
    estimated_cost: float = 0.0
    actual_cost: float = 0.0
    created: str = None
    updated: str = None
    comments: List[Comment] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []
        if self.comments is None:
            self.comments = []
        if self.created is None:
            self.created = datetime.now(timezone.utc).isoformat()
        if self.updated is None:
            self.updated = self.created
    
    def add_comment(self, author: str, content: str):
        comment = Comment.create(author, content)
        self.comments.append(comment)
        self.updated = datetime.now(timezone.utc).isoformat()
        return comment
    
    def update_status(self, status: str, author: str = None, comment: str = None):
        old_status = self.status
        self.status = status
        self.updated = datetime.now(timezone.utc).isoformat()
        
        if comment:
            self.add_comment(author or "system", comment)
        elif author:
            self.add_comment(author, f"Status changed: {old_status} → {status}")

@dataclass 
class Project:
    id: str
    title: str
    description: str
    status: str = "active"  # active, completed, paused, cancelled
    created: str = None
    updated: str = None
    tasks: Dict[str, Task] = None
    
    def __post_init__(self):
        if self.tasks is None:
            self.tasks = {}
        if self.created is None:
            self.created = datetime.now(timezone.utc).isoformat()
        if self.updated is None:
            self.updated = self.created
    
    def add_task(self, task: Task):
        self.tasks[task.id] = task
        self.updated = datetime.now(timezone.utc).isoformat()
    
    def get_task(self, task_id: str) -> Optional[Task]:
        return self.tasks.get(task_id)
    
    def get_ready_tasks(self) -> List[Task]:
        """Get tasks that are ready to work on (dependencies met)"""
        ready = []
        for task in self.tasks.values():
            if task.status in ["todo", "in_progress"]:
                deps_done = all(
                    self.tasks.get(dep_id, {}).status == "done" 
                    for dep_id in task.dependencies
                )
                if deps_done:
                    ready.append(task)
        return ready

class TaskBoard:
    def __init__(self, workspace_dir: str = "/home/stachebot/.openclaw/workspace"):
        self.workspace_dir = Path(workspace_dir)
        self.projects_dir = self.workspace_dir / "projects"
        self.projects_dir.mkdir(exist_ok=True)
        
    def _project_path(self, project_id: str) -> Path:
        return self.projects_dir / f"{project_id}.json"
    
    def create_project(self, project_id: str, title: str, description: str = "") -> Project:
        """Create a new project"""
        project = Project(
            id=project_id,
            title=title,
            description=description
        )
        self.save_project(project)
        return project
    
    def save_project(self, project: Project):
        """Save project to JSON file"""
        project_data = asdict(project)
        with open(self._project_path(project.id), 'w') as f:
            json.dump(project_data, f, indent=2)
    
    def load_project(self, project_id: str) -> Optional[Project]:
        """Load project from JSON file"""
        project_path = self._project_path(project_id)
        if not project_path.exists():
            return None
            
        with open(project_path, 'r') as f:
            data = json.load(f)
        
        # Reconstruct nested objects
        tasks = {}
        for task_id, task_data in data.get('tasks', {}).items():
            comments = [Comment(**c) for c in task_data.get('comments', [])]
            task_data['comments'] = comments
            tasks[task_id] = Task(**task_data)
        
        data['tasks'] = tasks
        return Project(**data)
    
    def list_projects(self) -> List[str]:
        """List all project IDs"""
        return [f.stem for f in self.projects_dir.glob("*.json")]
    
    def generate_task_id(self, project: Project) -> str:
        """Generate next task ID (TASK-001, TASK-002, etc.)"""
        existing_nums = []
        for task_id in project.tasks.keys():
            if task_id.startswith("TASK-"):
                try:
                    num = int(task_id.split("-")[1])
                    existing_nums.append(num)
                except:
                    pass
        
        next_num = max(existing_nums, default=0) + 1
        return f"TASK-{next_num:03d}"
    
    def add_task(self, project_id: str, title: str, description: str = "", 
                 assignee: str = None, dependencies: List[str] = None,
                 priority: str = "medium", estimated_cost: float = 0.0) -> Task:
        """Add task to project"""
        project = self.load_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")
        
        task = Task(
            id=self.generate_task_id(project),
            title=title,
            description=description,
            assignee=assignee,
            dependencies=dependencies or [],
            priority=priority,
            estimated_cost=estimated_cost
        )
        
        project.add_task(task)
        self.save_project(project)
        return task
    
    def update_task(self, project_id: str, task_id: str, **updates) -> Task:
        """Update task properties"""
        project = self.load_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")
        
        task = project.get_task(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        for key, value in updates.items():
            if hasattr(task, key):
                setattr(task, key, value)
        
        task.updated = datetime.now(timezone.utc).isoformat()
        self.save_project(project)
        return task
    
    def comment_on_task(self, project_id: str, task_id: str, author: str, content: str) -> Comment:
        """Add comment to task"""
        project = self.load_project(project_id)
        if not project:
            raise ValueError(f"Project {project_id} not found")
        
        task = project.get_task(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        comment = task.add_comment(author, content)
        self.save_project(project)
        return comment
    
    def format_project_board(self, project_id: str) -> str:
        """Format project as a readable board"""
        project = self.load_project(project_id)
        if not project:
            return f"Project {project_id} not found"
        
        board = f"# PROJECT: {project.title}\n"
        board += f"Status: {project.status}\n"
        board += f"Created: {project.created[:10]}\n\n"
        
        if project.description:
            board += f"{project.description}\n\n"
        
        # Group tasks by status
        statuses = ["todo", "in_progress", "done", "blocked"]
        
        for status in statuses:
            tasks = [t for t in project.tasks.values() if t.status == status]
            if not tasks:
                continue
                
            board += f"## {status.upper().replace('_', ' ')}\n"
            
            for task in sorted(tasks, key=lambda x: x.id):
                assignee = f" [@{task.assignee}]" if task.assignee else ""
                priority = f" ({task.priority})" if task.priority != "medium" else ""
                deps = f" [depends: {', '.join(task.dependencies)}]" if task.dependencies else ""
                cost = f" [${task.actual_cost:.2f}]" if task.actual_cost else f" [est: ${task.estimated_cost:.2f}]" if task.estimated_cost else ""
                
                board += f"- **{task.id}**: {task.title}{assignee}{priority}{deps}{cost}\n"
                
                if task.description:
                    board += f"  {task.description}\n"
                
                # Show recent comments
                recent_comments = task.comments[-2:] if task.comments else []
                for comment in recent_comments:
                    author = comment.author
                    content = comment.content[:100] + "..." if len(comment.content) > 100 else comment.content
                    board += f"  💬 @{author}: {content}\n"
                
                board += "\n"
        
        return board
    
    def get_project_summary(self, project_id: str) -> Dict[str, Any]:
        """Get project statistics"""
        project = self.load_project(project_id)
        if not project:
            return {}
        
        total_tasks = len(project.tasks)
        done_tasks = len([t for t in project.tasks.values() if t.status == "done"])
        in_progress = len([t for t in project.tasks.values() if t.status == "in_progress"])
        blocked = len([t for t in project.tasks.values() if t.status == "blocked"])
        
        total_estimated = sum(t.estimated_cost for t in project.tasks.values())
        total_actual = sum(t.actual_cost for t in project.tasks.values())
        
        return {
            "total_tasks": total_tasks,
            "completed": done_tasks,
            "in_progress": in_progress, 
            "blocked": blocked,
            "progress_percent": (done_tasks / total_tasks * 100) if total_tasks > 0 else 0,
            "estimated_cost": total_estimated,
            "actual_cost": total_actual
        }


# Global instance
board = TaskBoard()


def project_create(project_id: str, title: str, description: str = "") -> str:
    """Create new project - Command interface"""
    try:
        project = board.create_project(project_id, title, description)
        return f"✅ Created project '{title}' ({project_id})"
    except Exception as e:
        return f"❌ Error creating project: {e}"


def project_show(project_id: str) -> str:
    """Show project board - Command interface"""
    try:
        return board.format_project_board(project_id)
    except Exception as e:
        return f"❌ Error showing project: {e}"


def task_add(project_id: str, title: str, description: str = "", 
            assignee: str = None, depends: str = None,
            priority: str = "medium", cost: float = 0.0) -> str:
    """Add task to project - Command interface"""
    try:
        dependencies = depends.split(",") if depends else []
        dependencies = [d.strip() for d in dependencies]
        
        task = board.add_task(
            project_id=project_id,
            title=title,
            description=description,
            assignee=assignee,
            dependencies=dependencies,
            priority=priority,
            estimated_cost=cost
        )
        
        assignee_text = f" (assigned to @{assignee})" if assignee else ""
        return f"✅ Added {task.id}: {title}{assignee_text}"
    except Exception as e:
        return f"❌ Error adding task: {e}"


def task_update(project_id: str, task_id: str, status: str = None, 
               assignee: str = None, cost: float = None, 
               comment: str = None, author: str = "user") -> str:
    """Update task - Command interface"""
    try:
        updates = {}
        if status:
            updates['status'] = status
        if assignee:
            updates['assignee'] = assignee
        if cost is not None:
            updates['actual_cost'] = cost
            
        task = board.update_task(project_id, task_id, **updates)
        
        if comment:
            board.comment_on_task(project_id, task_id, author, comment)
        
        return f"✅ Updated {task_id}" + (f": {comment}" if comment else "")
    except Exception as e:
        return f"❌ Error updating task: {e}"


def task_comment(project_id: str, task_id: str, content: str, author: str = "user") -> str:
    """Add comment to task - Command interface"""
    try:
        comment = board.comment_on_task(project_id, task_id, author, content)
        
        # Show any @mentions
        mentions = comment.tags
        mention_text = f" (mentioned: {', '.join(f'@{t}' for t in mentions)})" if mentions else ""
        
        return f"💬 Comment added to {task_id}{mention_text}"
    except Exception as e:
        return f"❌ Error adding comment: {e}"


if __name__ == "__main__":
    # Quick test
    board = TaskBoard()
    
    # Create test project
    project = board.create_project("test", "Test Project", "A test project for the task board")
    
    # Add some tasks
    task1 = board.add_task("test", "Setup database", "Configure PostgreSQL", assignee="backend-agent")
    task2 = board.add_task("test", "Build API", "Create REST endpoints", 
                          assignee="backend-agent", dependencies=["TASK-001"])
    task3 = board.add_task("test", "Frontend components", "React components",
                          assignee="frontend-agent", dependencies=["TASK-002"])
    
    # Add some comments
    board.comment_on_task("test", "TASK-001", "backend-agent", "Database setup complete ✅")
    board.comment_on_task("test", "TASK-002", "backend-agent", "@frontend-agent API endpoints are ready for integration")
    
    # Update task status
    board.update_task("test", "TASK-001", status="done")
    
    # Show the board
    print(board.format_project_board("test"))