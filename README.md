# 🤖 AI Agent Orchestration System

> **Cron-scheduled AI agents with collaborative task boards, GitHub integration, and intelligent cost optimization**

A complete system for building software projects using specialized AI agents that work together efficiently through scheduled automation.

## ✨ Features

- **🕐 Cron-Scheduled Agents**: Specialists work in 15-minute windows with no overlaps
- **📋 Collaborative Task Boards**: Projects, tasks, comments, and @mentions between agents  
- **🐙 GitHub Integration**: Automatic repository creation and regular commits
- **💰 Cost Optimization**: 93% token savings through smart model selection
- **🎯 Auto-Orchestration**: Just describe what you want, system handles the rest
- **🔄 Professional Workflow**: Complete development history and audit trail

## 🏗️ Architecture

### Agent Specialists
- **🏗️ Architect** (`:00`, Opus) - System design, tech stack decisions
- **🔍 Researcher** (`:20`, Sonnet) - Documentation, API research, best practices  
- **👨‍💻 Coder** (`:40`, Sonnet) - Implementation, features, commits to GitHub
- **🧪 QA** (`:55`, Sonnet) - Testing, validation, bug detection

### Cost Efficiency
- **Before**: Continuous agents + all Opus = ~$60/project
- **After**: Scheduled specialists + smart models = ~$4/project  
- **Savings**: 93% reduction in token costs

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install requests
```

### 2. Set Up GitHub Integration (Optional)
```bash
# Get token from https://github.com/settings/tokens
echo "GITHUB_ACCESS_TOKEN=your_token_here" > ~/.openclaw/credentials/github
```

### 3. Start Building
```python
from src.agent_commands import process_user_input

# Automatically creates project board + GitHub repo + scheduled agents
result = process_user_input("Build a todo app with authentication")
print(result)
```

## 💬 Usage Examples

### Create a Project
```
Input: "Build a cryptocurrency price tracker"

Output: 
🎯 Project Orchestration Activated
- Project: cryptocurrency-price-tracker  
- GitHub: https://github.com/user/cryptocurrency-price-tracker
- 6 tasks created and assigned
- 4 agents scheduled (architect, researcher, coder, qa)
- Estimated cost: $3.50 (vs $15+ manual)
```

### Agent Collaboration
```
@architect: "Architecture complete! React + FastAPI + Redis"
@researcher: "@coder found excellent crypto API docs"  
@coder: "Backend 80% done. @qa ready for testing?"
@you: "Can we add dark mode?"
@coder: "Absolutely! Adding dark mode toggle next session"
```

### Task Management
```bash
# View project board
/board show crypto-tracker

# Add feedback  
/task comment TASK-003 "Please add rate limiting to API"

# Manual agent wake-up
/spawn --model sonnet "coder wake-up prompt"
```

## 📁 Project Structure

```
src/
├── task_board.py          # Core project/task management
├── orchestrate.py         # Project analysis & task generation  
├── cron_orchestration.py  # Cron scheduling system
├── github_integration.py  # GitHub API integration
├── agent_commands.py      # Command interface (/task, /project)
└── main_orchestration.py  # Main integration layer

agents/
├── architect.md           # Architecture agent behavior
├── researcher.md          # Research agent behavior
├── coder.md              # Coding agent behavior  
└── qa.md                 # QA agent behavior

docs/
├── COMPLETE_SYSTEM.md     # Full system overview
├── ORCHESTRATION.md       # Auto-orchestration guide
├── GITHUB_SETUP_COMPLETE.md # GitHub integration guide
└── cron_agents.md         # Cron scheduling details
```

## 🔧 Core Components

### Task Board System
- JSON-based project and task storage
- Comments with @mentions between agents
- Status tracking and dependency management
- Command interface: `/project`, `/task`, `/board`

### Orchestration Engine  
- Auto-analyzes requests (build vs status vs command)
- Breaks down projects into tasks with dependencies
- Smart agent assignment based on capabilities
- Cost estimation and optimization

### GitHub Integration
- Automatic repository creation for projects
- Proper project structure generation
- Commit automation for coder agent
- Professional development workflow

### Cron Scheduling
- Staggered 15-minute work windows
- No agent overlap to prevent conflicts
- Token-efficient scheduled work cycles
- Automatic wake-up and coordination

## 📊 Token Economics

### Cost Breakdown (per 4-hour development cycle)
- **Architect** (Opus): $3.00 - Critical architectural decisions  
- **Researcher** (Sonnet): $0.30 - Documentation and API research
- **Coder** (Sonnet): $0.50 - Implementation and feature building
- **QA** (Sonnet): $0.20 - Testing and validation
- **Total**: $4.00 vs $60+ with continuous Opus agents

### Efficiency Gains
- **75% fewer API calls** through scheduled work
- **Smart model selection** - Opus only when needed
- **Batched operations** - agents work on multiple tasks per session
- **Parallel development** - multiple agents can work simultaneously

## 🎯 Integration with OpenClaw

This system is designed to work with [OpenClaw](https://github.com/openclaw/openclaw):

### Setup
1. Install OpenClaw
2. Copy files to workspace directory  
3. Configure GitHub credentials (optional)
4. Create cron jobs for agents

### Usage
```python
# In your main OpenClaw agent
from main_orchestration import orchestrate_and_respond

# This processes every user input through orchestration
result, should_continue = orchestrate_and_respond(user_input)
if result:
    return result  # Orchestration handled it
else:
    # Continue with normal chat
```

## 🛠️ Development Workflow

### Starting a Project
1. User describes project: "Build a weather app"
2. System creates project board with task breakdown
3. GitHub repository created automatically  
4. Cron jobs scheduled for all agents
5. Agents begin working at scheduled intervals

### During Development  
1. **Architect** (:00) - Designs system architecture
2. **Researcher** (:20) - Finds APIs and documentation
3. **Coder** (:40) - Implements features, commits to GitHub  
4. **QA** (:55) - Tests implementation, reports issues
5. **Repeat** until project complete

### Monitoring Progress
- View project boards: `/board show project-name`
- Check GitHub commits for development history
- Add feedback: `/task comment TASK-001 "Add feature X"`
- Manual agent wake-up when needed

## 📚 Documentation

- **[Complete System Overview](docs/COMPLETE_SYSTEM.md)** - Full feature documentation
- **[Orchestration Guide](docs/ORCHESTRATION.md)** - How auto-orchestration works  
- **[GitHub Integration](docs/GITHUB_SETUP_COMPLETE.md)** - Setting up GitHub features
- **[Cron Scheduling](docs/cron_agents.md)** - Agent scheduling details
- **[Agent Behaviors](agents/)** - Individual agent specifications

## 🤝 Contributing

This is an open system designed to be extended:

- **Add new agent types** - Create behavior files in `agents/`
- **Enhance orchestration** - Improve project analysis in `orchestrate.py`  
- **Better scheduling** - Optimize cron timing in `cron_orchestration.py`
- **UI improvements** - Build web dashboard for project boards

## 📄 License

MIT License - Feel free to use and modify for your own AI agent systems.

## 🎉 Built With AI Agents

This entire system was built using the orchestration approach it implements - AI agents working together efficiently to create something larger than any individual agent could build alone.

---

**Ready to build something? Just describe what you want and watch the AI agents work together!** 🚀