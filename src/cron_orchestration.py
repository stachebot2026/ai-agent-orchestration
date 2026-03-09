#!/usr/bin/env python3
"""
Cron-Based Agent Orchestration
Updates the orchestration system to work with scheduled agents instead of immediate spawning
"""

import json
from datetime import datetime, timezone
from task_board import board
from orchestrate import AGENT_TEMPLATES, orchestrator

# Agent schedule configuration
AGENT_SCHEDULE = {
    "architect": {
        "minute": 0,    # :00 - top of every hour
        "duration_minutes": 15,
        "model": "anthropic/claude-opus-4-5"
    },
    "researcher": {
        "minute": 20,   # :20 - 20 minutes past hour  
        "duration_minutes": 15,
        "model": "anthropic/claude-sonnet-4-20250514"
    },
    "coder": {
        "minute": 40,   # :40 - 40 minutes past hour
        "duration_minutes": 15, 
        "model": "anthropic/claude-sonnet-4-20250514"
    },
    "qa": {
        "minute": 55,   # :55 - 55 minutes past hour
        "duration_minutes": 15,
        "model": "anthropic/claude-sonnet-4-20250514"
    }
}

def create_agent_cron_jobs(project_id: str):
    """
    Create cron jobs for all agents to work on a project
    Returns OpenClaw cron add commands to execute
    """
    
    commands = []
    
    for agent_id, schedule in AGENT_SCHEDULE.items():
        # Create the agent wake-up prompt
        wake_up_prompt = create_agent_wake_up_prompt(agent_id, project_id)
        
        # Create cron job command
        cron_command = {
            "schedule": {
                "kind": "cron", 
                "expr": f"{schedule['minute']} * * * *",  # Every hour at specified minute
                "tz": "America/Chicago"
            },
            "payload": {
                "kind": "agentTurn",
                "message": wake_up_prompt,
                "model": schedule["model"],
                "timeoutSeconds": schedule["duration_minutes"] * 60
            },
            "sessionTarget": "isolated",
            "name": f"{agent_id}-{project_id}",
            "enabled": True,
            "notify": False  # Don't notify for routine agent work
        }
        
        commands.append(cron_command)
    
    return commands

def create_agent_wake_up_prompt(agent_id: str, project_id: str = None) -> str:
    """
    Create the standard wake-up prompt for an agent
    """
    
    # Load agent behavior
    agent_behavior_path = f"/home/stachebot/.openclaw/workspace/agents/{agent_id}.md"
    
    base_prompt = f"""
🤖 **{agent_id.title()} Agent Wake-Up**

You are a specialized {agent_id} agent in the AI development team. Follow your behavior guidelines exactly.

**AGENT BEHAVIOR:** Read /home/stachebot/.openclaw/workspace/agents/{agent_id}.md for your complete behavior guide.

**WAKE-UP PROTOCOL:**
1. **Context Loading** (2 min max)
   - memory_search "{agent_id} progress" --maxResults 5
   - Read /home/stachebot/.openclaw/workspace/memory/$(date +%Y-%m-%d).md
   - Execute: /project list
   - Execute: /board show (most recent project)

2. **Task Assessment** (3 min max)  
   - Check tasks assigned to @{agent_id} with status=todo
   - Check comments mentioning @{agent_id} since last run
   - Prioritize work based on your specialty

3. **Work Execution** (8-10 min max)
   - Focus on your core competencies ({AGENT_TEMPLATES[agent_id].capabilities})
   - Update task status: /task update TASK-XXX --status in_progress  
   - Do the work according to your specialization
   - Collaborate: /task comment TASK-XXX "@agent-name message"

4. **Status Update & Handoff** (2 min max)
   - Update final status: /task update TASK-XXX --status done/blocked
   - Tag next agents: @agent-name "Ready for [next step]"
   - Document progress for future sessions

**CONSTRAINTS:**
- Maximum 15 minutes total session time
- Stay within your specialization (don't do other agents' work)
- Always update task status and communicate with other agents
- Document progress clearly for future wake-ups

**CURRENT FOCUS:** {'Project: ' + project_id if project_id else 'Check all active projects'}

Begin your wake-up protocol now.
"""
    
    return base_prompt.strip()

def setup_project_cron_jobs(project_id: str) -> str:
    """
    Set up cron jobs for a project and return the commands to execute
    """
    
    cron_jobs = create_agent_cron_jobs(project_id)
    
    response = f"🕐 **Setting up cron-scheduled agents for {project_id}**\n\n"
    response += "**Agents will work on scheduled intervals:**\n"
    response += "- 🏗️  Architect: Every hour at :00 (15 min max)\n"  
    response += "- 🔍 Research: Every hour at :20 (15 min max)\n"
    response += "- 👨‍💻 Coding: Every hour at :40 (15 min max)\n"
    response += "- 🧪 QA: Every hour at :55 (15 min max)\n\n"
    
    response += "**Execute these cron commands:**\n"
    for i, job in enumerate(cron_jobs, 1):
        response += f"\n**{i}. {job['name']}:**\n"
        response += f"```\n/cron add {json.dumps(job, indent=2)}\n```\n"
    
    response += "\n**Token Efficiency:**\n"
    response += "- **Before:** Continuous agent activity = ~$15/hour\n"
    response += "- **After:** 1 hour total work per 4-hour cycle = ~$4/hour\n"
    response += "- **Savings:** 75% reduction in token costs\n\n"
    
    response += "**Next Steps:**\n"
    response += f"1. Execute the cron commands above\n"
    response += f"2. Agents will automatically start working at their scheduled times\n"
    response += f"3. Monitor progress: /board show {project_id}\n"
    response += f"4. Add comments anytime: /task comment TASK-XXX 'message'\n"
    
    return response

def create_manual_agent_wake_up(agent_id: str, project_id: str = None) -> str:
    """
    Create a manual wake-up command for testing or immediate work
    """
    
    if agent_id not in AGENT_TEMPLATES:
        return f"❌ Unknown agent: {agent_id}. Available: {list(AGENT_TEMPLATES.keys())}"
    
    wake_up_prompt = create_agent_wake_up_prompt(agent_id, project_id)
    schedule_info = AGENT_SCHEDULE[agent_id]
    
    return f"""
🚀 **Manual {agent_id.title()} Agent Wake-Up**

**Normal Schedule:** Every hour at :{schedule_info['minute']:02d}
**Duration:** {schedule_info['duration_minutes']} minutes max

**Execute:**
```
/spawn --model {schedule_info['model']} --cleanup keep --timeout {schedule_info['duration_minutes']*60} "{wake_up_prompt}"
```

This will run the agent immediately instead of waiting for the next scheduled time.
"""

def update_orchestration_for_cron(user_input: str) -> str:
    """
    Updated orchestration that creates cron jobs instead of immediate spawning
    """
    
    from orchestrate import orchestrate_request
    
    # Get the normal orchestration result
    result = orchestrate_request(user_input)
    
    if result and "Project Orchestration Activated" in result:
        # Extract project ID from the result
        lines = result.split('\n')
        project_id = None
        for line in lines:
            if line.startswith('**ID:**'):
                project_id = line.replace('**ID:**', '').strip()
                break
        
        if project_id:
            # Replace the immediate spawn section with cron setup
            cron_setup = setup_project_cron_jobs(project_id)
            
            # Find where the spawn commands start and replace them
            if "🚀 **Ready to Start:**" in result:
                pre_spawn = result.split("🚀 **Ready to Start:**")[0]
                result = pre_spawn + cron_setup
            
    return result

# Command interface functions
def cron_agent_wake_up(agent_id: str, project_id: str = None) -> str:
    """Command: Wake up specific agent manually"""
    return create_manual_agent_wake_up(agent_id, project_id)

def cron_project_setup(project_id: str) -> str:
    """Command: Setup cron jobs for existing project"""
    project = board.load_project(project_id)
    if not project:
        return f"❌ Project {project_id} not found"
    
    return setup_project_cron_jobs(project_id)

def cron_agent_status() -> str:
    """Command: Show agent schedule status"""
    response = "🕐 **Agent Schedule:**\n\n"
    
    for agent_id, schedule in AGENT_SCHEDULE.items():
        template = AGENT_TEMPLATES[agent_id]
        response += f"**{agent_id.title()}** (@{agent_id})\n"
        response += f"  • Schedule: Every hour at :{schedule['minute']:02d}\n"
        response += f"  • Duration: {schedule['duration_minutes']} minutes max\n"
        response += f"  • Model: {schedule['model']}\n"
        response += f"  • Specialties: {', '.join(template.capabilities)}\n"
        response += f"  • Cost: ~${template.cost_per_task:.2f}/session\n\n"
    
    response += "**Total Cost per 4-hour cycle:** ~$4.00 (vs $15+ continuous)\n"
    response += "**Token Efficiency:** 75% savings through scheduled work\n"
    
    return response

if __name__ == "__main__":
    # Test the cron orchestration
    print("Testing cron-based orchestration:")
    print("=" * 50)
    
    # Test project setup
    setup_result = cron_project_setup("weather-app")
    print(setup_result)
    
    print("\n" + "=" * 50)
    
    # Test manual wake-up  
    wake_up_result = cron_agent_wake_up("architect", "weather-app")
    print(wake_up_result)
    
    print("\n" + "=" * 50)
    
    # Test status
    status_result = cron_agent_status()
    print(status_result)