#!/usr/bin/env python3
"""
AI Agent Orchestration System
Integrates task board with automatic agent spawning and coordination
"""

import re
import json
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from task_board import board, project_create, project_show, task_add, task_update, task_comment
from github_integration import create_github_repo_for_project

@dataclass
class AgentTemplate:
    id: str
    name: str
    model: str
    capabilities: List[str]
    cost_per_task: float
    system_prompt: str
    cleanup: str = "keep"
    timeout_minutes: int = 30

# Pre-defined agent templates
AGENT_TEMPLATES = {
    "architect": AgentTemplate(
        id="architect",
        name="Architecture Agent", 
        model="anthropic/claude-opus-4-5",
        capabilities=["system_design", "tech_decisions", "code_review", "planning"],
        cost_per_task=3.0,
        system_prompt="""You are an expert software architect. Design robust, scalable systems with best practices. 
        
When working on tasks:
- Use /task update TASK-XXX --status in_progress --comment "Starting architecture design"
- Use /task comment TASK-XXX "@agent-name message" to collaborate with other agents
- When complete: /task update TASK-XXX --status done --comment "Architecture complete: [summary]"
- Always include cost estimates and technical decisions in your updates""",
        timeout_minutes=45
    ),
    
    "coder": AgentTemplate(
        id="coder",
        name="Coding Agent",
        model="anthropic/claude-sonnet-4-20250514", 
        capabilities=["implementation", "refactoring", "debugging", "testing"],
        cost_per_task=0.5,
        system_prompt="""You are a skilled software developer. Write clean, efficient code with good practices.

When working on tasks:
- Use /task update TASK-XXX --status in_progress --comment "Starting implementation" 
- Use /task comment TASK-XXX "@agent-name question" to ask other agents for clarification
- Implement with tests and documentation
- When complete: /task update TASK-XXX --status done --comment "Implementation complete: [what you built]"
- Include code snippets and setup instructions in comments""",
        timeout_minutes=30
    ),
    
    "researcher": AgentTemplate(
        id="researcher", 
        name="Research Agent",
        model="anthropic/claude-sonnet-4-20250514",
        capabilities=["web_search", "documentation", "api_exploration", "analysis"],
        cost_per_task=0.3,
        system_prompt="""You are a research specialist. Find accurate, current information and provide thorough analysis.

When working on tasks:
- Use /task update TASK-XXX --status in_progress --comment "Starting research"
- Use web_search tool for current information  
- Use /task comment TASK-XXX "@agent-name findings" to share results with other agents
- When complete: /task update TASK-XXX --status done --comment "Research complete: [key findings]"
- Always include links and sources in your updates""",
        timeout_minutes=20
    ),
    
    "qa": AgentTemplate(
        id="qa",
        name="QA Agent", 
        model="anthropic/claude-sonnet-4-20250514",
        capabilities=["testing", "validation", "bug_detection", "quality_assurance"],
        cost_per_task=0.2,
        system_prompt="""You are a QA engineer focused on quality and testing.

When working on tasks:
- Use /task update TASK-XXX --status in_progress --comment "Starting QA review"
- Test thoroughly and document findings
- Use /task comment TASK-XXX "@coder-agent found issue: [details]" to report problems  
- When complete: /task update TASK-XXX --status done --comment "QA complete: [test results]"
- Include test coverage and any issues found""",
        timeout_minutes=25
    )
}

class ProjectOrchestrator:
    def __init__(self):
        self.current_project = None
        
    def analyze_request(self, user_input: str) -> Dict:
        """Analyze user request and determine if orchestration is needed"""
        user_input_lower = user_input.lower()
        
        # Simple patterns for now - can be enhanced with ML later
        build_patterns = [
            r'build\s+(?:a|an)?\s*(.+?)(?:\s+with\s+(.+))?$',
            r'create\s+(?:a|an)?\s*(.+?)(?:\s+with\s+(.+))?$',
            r'make\s+(?:a|an)?\s*(.+?)(?:\s+with\s+(.+))?$',
            r'develop\s+(?:a|an)?\s*(.+?)(?:\s+with\s+(.+))?$'
        ]
        
        for pattern in build_patterns:
            match = re.search(pattern, user_input_lower)
            if match:
                project_type = match.group(1).strip()
                features = match.group(2) if match.group(2) else ""
                
                return {
                    "action": "build_project",
                    "project_type": project_type,
                    "features": features,
                    "complexity": self._assess_complexity(user_input),
                    "original_request": user_input
                }
        
        # Check for task board commands
        task_patterns = [
            r'/project\s+(\w+)',
            r'/task\s+(\w+)', 
            r'/board\s*(\w*)'
        ]
        
        for pattern in task_patterns:
            match = re.search(pattern, user_input)
            if match:
                return {
                    "action": "task_command",
                    "command": user_input,
                    "original_request": user_input
                }
        
        # Simple questions and status checks
        simple_patterns = [
            r'what\s+is\s+the\s+status',
            r'show\s+me\s+the',
            r'how\s+is\s+the',
            r'list\s+projects'
        ]
        
        for pattern in simple_patterns:
            if re.search(pattern, user_input_lower):
                return {
                    "action": "status_check",
                    "original_request": user_input
                }
        
        return {
            "action": "direct_response",
            "original_request": user_input
        }
    
    def _assess_complexity(self, user_input: str) -> str:
        """Assess project complexity based on keywords"""
        high_complexity_keywords = [
            "microservices", "distributed", "scalable", "enterprise",
            "real-time", "machine learning", "ai", "blockchain",
            "authentication", "payment", "security", "database"
        ]
        
        medium_complexity_keywords = [
            "api", "backend", "frontend", "dashboard", "crud",
            "user management", "file upload", "search", "filtering"
        ]
        
        user_lower = user_input.lower()
        
        if any(keyword in user_lower for keyword in high_complexity_keywords):
            return "high"
        elif any(keyword in user_lower for keyword in medium_complexity_keywords):
            return "medium"
        else:
            return "low"
    
    def create_project_plan(self, analysis: Dict) -> Tuple[str, List[Dict]]:
        """Create project and initial task breakdown"""
        project_type = analysis["project_type"]
        features = analysis.get("features", "")
        complexity = analysis["complexity"]
        
        # Generate project ID from type
        project_id = re.sub(r'[^a-zA-Z0-9]', '-', project_type.lower()).strip('-')
        # Ensure reasonable length
        if len(project_id) > 20:
            words = project_id.split('-')
            project_id = '-'.join(words[:3])[:20]
        # Ensure minimum length
        if len(project_id) < 3:
            project_id = f"project-{len(board.list_projects()) + 1}"
        
        # Create base project
        title = f"{project_type.title()}"
        if features:
            title += f" with {features}"
            
        description = analysis["original_request"]
        
        project_create(project_id, title, description)
        
        # Generate initial tasks based on project type
        tasks = self._generate_initial_tasks(project_type, features, complexity)
        
        # Add tasks to project
        task_results = []
        for task_def in tasks:
            result = task_add(
                project_id=project_id,
                title=task_def["title"],
                description=task_def["description"],
                assignee=task_def.get("assignee"),
                depends=task_def.get("dependencies"),
                priority=task_def.get("priority", "medium"),
                cost=task_def.get("estimated_cost", 0.0)
            )
            task_results.append(result)
        
        self.current_project = project_id
        
        # Create GitHub repository for the project
        github_result = create_github_repo_for_project(project_id, title, description, project_type)
        task_results.append(f"📦 GitHub Integration: {github_result}")
        
        return project_id, task_results
    
    def _generate_initial_tasks(self, project_type: str, features: str, complexity: str) -> List[Dict]:
        """Generate initial task breakdown based on project type"""
        
        # Base tasks for any software project
        base_tasks = [
            {
                "title": "Architecture Design",
                "description": f"Design system architecture for {project_type}. Choose tech stack, define components, and create technical specifications.",
                "assignee": "architect",
                "priority": "high",
                "estimated_cost": 2.0 if complexity == "low" else 3.0 if complexity == "medium" else 5.0
            }
        ]
        
        # Project type specific tasks
        if "app" in project_type or "application" in project_type:
            base_tasks.extend([
                {
                    "title": "Technology Research", 
                    "description": f"Research best practices and libraries for {project_type}. Include setup requirements and dependencies.",
                    "assignee": "researcher",
                    "priority": "medium",
                    "estimated_cost": 0.3,
                    "dependencies": "TASK-001"
                },
                {
                    "title": "Backend Implementation",
                    "description": f"Implement backend services for {project_type}. Include API endpoints, database setup, and core business logic.",
                    "assignee": "coder", 
                    "priority": "high",
                    "estimated_cost": 1.0 if complexity == "low" else 1.5 if complexity == "medium" else 2.5,
                    "dependencies": "TASK-001,TASK-002"
                },
                {
                    "title": "Frontend Implementation", 
                    "description": f"Build user interface for {project_type}. Include responsive design and user experience.",
                    "assignee": "coder",
                    "priority": "high", 
                    "estimated_cost": 0.8 if complexity == "low" else 1.2 if complexity == "medium" else 2.0,
                    "dependencies": "TASK-003"
                },
                {
                    "title": "Integration & Testing",
                    "description": f"Test {project_type} end-to-end. Validate functionality and fix any issues.",
                    "assignee": "qa",
                    "priority": "medium",
                    "estimated_cost": 0.3,
                    "dependencies": "TASK-003,TASK-004"
                }
            ])
        
        elif "api" in project_type:
            base_tasks.extend([
                {
                    "title": "API Design",
                    "description": f"Design REST API endpoints for {project_type}. Define request/response schemas and authentication.",
                    "assignee": "architect", 
                    "priority": "high",
                    "estimated_cost": 1.5,
                    "dependencies": "TASK-001"
                },
                {
                    "title": "API Implementation",
                    "description": f"Implement API endpoints with validation, error handling, and documentation.",
                    "assignee": "coder",
                    "priority": "high",
                    "estimated_cost": 1.2,
                    "dependencies": "TASK-002"
                },
                {
                    "title": "API Testing",
                    "description": f"Test API endpoints thoroughly. Include unit tests, integration tests, and load testing.",
                    "assignee": "qa", 
                    "priority": "medium",
                    "estimated_cost": 0.4,
                    "dependencies": "TASK-003"
                }
            ])
        
        # Add feature-specific tasks
        if features:
            if "auth" in features.lower():
                base_tasks.append({
                    "title": "Authentication System",
                    "description": "Implement user authentication with registration, login, and session management.",
                    "assignee": "coder",
                    "priority": "high", 
                    "estimated_cost": 0.8,
                    "dependencies": "TASK-001"
                })
            
            if "database" in features.lower():
                base_tasks.append({
                    "title": "Database Schema", 
                    "description": "Design and implement database schema with proper relationships and indexing.",
                    "assignee": "architect",
                    "priority": "high",
                    "estimated_cost": 0.5,
                    "dependencies": "TASK-001"
                })
        
        # Always add documentation task at the end
        base_tasks.append({
            "title": "Documentation",
            "description": f"Create comprehensive documentation for {project_type}. Include setup instructions, API docs, and usage examples.",
            "assignee": "researcher",
            "priority": "low", 
            "estimated_cost": 0.2,
            "dependencies": ",".join([f"TASK-{i:03d}" for i in range(1, len(base_tasks) + 1)])
        })
        
        return base_tasks
    
    def get_next_ready_tasks(self, project_id: str) -> List:
        """Get tasks that are ready to be worked on"""
        project = board.load_project(project_id)
        if not project:
            return []
        
        ready_tasks = project.get_ready_tasks()
        return [task for task in ready_tasks if task.status == "todo"]
    
    def spawn_agent_for_task(self, project_id: str, task_id: str) -> str:
        """Spawn appropriate agent for a specific task"""
        project = board.load_project(project_id)
        if not project:
            return f"❌ Project {project_id} not found"
        
        task = project.get_task(task_id)
        if not task:
            return f"❌ Task {task_id} not found"
        
        if not task.assignee or task.assignee not in AGENT_TEMPLATES:
            return f"❌ No valid assignee for task {task_id}"
        
        agent_template = AGENT_TEMPLATES[task.assignee]
        
        # Create the task prompt for the agent
        task_prompt = f"""
PROJECT: {project.title}
TASK: {task.id} - {task.title}

DESCRIPTION:
{task.description}

DEPENDENCIES: {', '.join(task.dependencies) if task.dependencies else 'None'}
PRIORITY: {task.priority}
ESTIMATED COST: ${task.estimated_cost:.2f}

INSTRUCTIONS:
{agent_template.system_prompt}

To update your progress, use these commands:
- /task update {task.id} --status in_progress --comment "Starting work"
- /task comment {task.id} "@agent-name message" (to collaborate)
- /task update {task.id} --status done --comment "Completed: [summary]" (when finished)

Project context available via: /board show {project_id}
"""
        
        # This would integrate with sessions_spawn - for now return the prompt
        return f"""
🚀 **Ready to spawn {agent_template.name}** 

**Command:** sessions_spawn(
    task="{task_prompt}",
    model="{agent_template.model}",
    label="{project_id}-{task_id}",
    cleanup="{agent_template.cleanup}",
    timeout_minutes={agent_template.timeout_minutes}
)

**Estimated cost:** ${agent_template.cost_per_task:.2f}
"""

# Global orchestrator instance  
orchestrator = ProjectOrchestrator()

def orchestrate_request(user_input: str) -> str:
    """Main orchestration entry point"""
    analysis = orchestrator.analyze_request(user_input)
    
    if analysis["action"] == "build_project":
        project_id, task_results = orchestrator.create_project_plan(analysis)
        
        response = f"🎯 **Project Orchestration Activated**\n\n"
        response += f"**Project:** {analysis['project_type'].title()}\n"
        response += f"**Complexity:** {analysis['complexity']}\n"
        response += f"**ID:** {project_id}\n\n"
        
        response += "**Tasks Created:**\n"
        for result in task_results:
            response += f"  {result}\n"
        
        response += f"\n📋 **Board:** /board show {project_id}\n"
        
        # Show ready tasks
        ready_tasks = orchestrator.get_next_ready_tasks(project_id)
        if ready_tasks:
            response += f"\n🚀 **Ready to Start:**\n"
            for task in ready_tasks:
                spawn_info = orchestrator.spawn_agent_for_task(project_id, task.id)
                response += f"\n{spawn_info}\n"
        
        return response
    
    elif analysis["action"] == "task_command":
        # Parse and execute task board commands
        command = analysis["command"].strip()
        
        if command.startswith("/project"):
            parts = command.split()
            if len(parts) >= 3 and parts[1] == "show":
                return project_show(parts[2])
            elif len(parts) >= 4 and parts[1] == "create":
                return project_create(parts[2], " ".join(parts[3:]))
        
        elif command.startswith("/board"):
            parts = command.split()
            if len(parts) >= 3 and parts[1] == "show":
                return project_show(parts[2])
        
        elif command.startswith("/task"):
            # More complex task command parsing would go here
            return "Task commands: /task add, /task update, /task comment"
        
        return f"Command not recognized: {command}"
    
    elif analysis["action"] == "status_check":
        if orchestrator.current_project:
            return project_show(orchestrator.current_project)
        else:
            projects = board.list_projects()
            if projects:
                return f"Available projects: {', '.join(projects)}\nUse /board show <project-id> to view details"
            else:
                return "No active projects. Start one by saying 'Build a...' or 'Create a...'"
    
    else:
        return None  # Let normal chat handling take over

if __name__ == "__main__":
    # Test orchestration
    test_requests = [
        "Build a weather app with location search",
        "Create a REST API for user management", 
        "/board show weather-app",
        "What's the status of my projects?"
    ]
    
    for request in test_requests:
        print(f"\n{'='*50}")
        print(f"REQUEST: {request}")
        print(f"{'='*50}")
        result = orchestrate_request(request)
        if result:
            print(result)
        else:
            print("→ Would handle as normal chat")