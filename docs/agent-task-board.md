# Agent Task Board System

## Vision
A collaborative project management system where Opus plans projects, spawned agents execute tasks, and everyone (including you) can communicate and coordinate.

## Core Features

### 1. **Project Planning** (Opus/Main Agent)
When you say "Build a trading app", I automatically:
```
PROJECT: Trading App
├── TASK-001: Architecture Design [ASSIGNED: @main-agent] [STATUS: todo]
├── TASK-002: Research Trading APIs [ASSIGNED: @research-agent] [STATUS: todo] 
├── TASK-003: Backend Implementation [ASSIGNED: @coding-agent] [STATUS: blocked] [DEPENDS: TASK-001]
├── TASK-004: Frontend Dashboard [ASSIGNED: @coding-agent] [STATUS: blocked] [DEPENDS: TASK-001,TASK-002]
├── TASK-005: Integration Testing [ASSIGNED: @qa-agent] [STATUS: blocked] [DEPENDS: TASK-003,TASK-004]
└── TASK-006: Documentation [ASSIGNED: @docs-agent] [STATUS: blocked] [DEPENDS: ALL]
```

### 2. **Agent Communication**
Agents can tag each other for input:
```
TASK-003: Backend Implementation
├── @coding-agent: "Started FastAPI setup. Question about auth approach."
├── @coding-agent: "@research-agent what did you find about OAuth vs JWT?"
├── @research-agent: "@coding-agent JWT is simpler for this use case. Here's why..."
└── @main-agent: "Great collaboration! Proceed with JWT."
```

### 3. **User Interaction**
You can jump in anywhere:
```
TASK-004: Frontend Dashboard  
├── @coding-agent: "Dashboard layout complete. Preview ready."
├── @aj: "Love the design! Can we add dark mode?"
├── @coding-agent: "Absolutely! Adding dark mode toggle now."
└── @coding-agent: "Dark mode implemented ✅"
```

## Technical Implementation

### 1. **Task Board Format** (JSON)
```json
{
  "project": "trading-app",
  "created": "2026-03-08T19:51:00Z",
  "status": "in_progress",
  "tasks": {
    "TASK-001": {
      "title": "Architecture Design",
      "description": "Design system architecture and tech stack",
      "status": "in_progress", 
      "priority": "high",
      "assignee": "main-agent",
      "dependencies": [],
      "estimatedCost": "$3.00",
      "actualCost": "$2.10",
      "created": "2026-03-08T19:51:00Z",
      "updated": "2026-03-08T20:15:00Z",
      "comments": [
        {
          "author": "main-agent",
          "timestamp": "2026-03-08T20:15:00Z", 
          "content": "Architecture complete. FastAPI + React + PostgreSQL stack chosen.",
          "tags": ["@research-agent"]
        }
      ]
    }
  }
}
```

### 2. **Board Management Commands**

```bash
# Create new project
/project create "trading-app" "Build a trading dashboard"

# Add task 
/task add "Implement user auth" --assignee coding-agent --depends TASK-001

# Update task status
/task update TASK-003 --status in_progress --comment "Starting backend work"

# Tag an agent
/task comment TASK-003 "@research-agent what's the best trading API?"

# View board
/board show
/board show --project trading-app
```

### 3. **Agent Integration**

**When I spawn an agent, I automatically:**
```python
# Spawn with task context
sessions_spawn(
    agentId="coder", 
    task=f"""
    Work on: {task.title}
    Description: {task.description}
    
    Use /task update {task.id} to report progress.
    Use /task comment {task.id} "@agent-name message" to collaborate.
    
    When complete, set status to 'done' and summarize results.
    """,
    model="sonnet"
)
```

**Agents can update their tasks:**
```bash
# From any agent
/task update TASK-003 --status in_progress --comment "FastAPI setup complete"
/task comment TASK-003 "@qa-agent ready for initial testing when you have time"
```

### 4. **Board UI Options**

**Option A: File-based** (quick start)
```
/workspace/projects/trading-app/
├── board.json           # Task data
├── comments.json        # All comments  
└── README.md           # Auto-generated project summary
```

**Option B: Web UI** (later)
- Simple React dashboard
- Real-time updates
- Drag/drop task management
- Comment threads per task

**Option C: Integration** (future)
- Linear/GitHub issues sync
- Slack/Discord notifications
- Calendar integration for deadlines

## Workflow Examples

### Starting a Project
```
You: "Build a weather app with location search"

Me (Opus): "Creating project board..."
    
PROJECT: Weather App
├── TASK-001: API Research [ASSIGNED: @research-agent] 
├── TASK-002: UI Design [ASSIGNED: @design-agent]
├── TASK-003: Backend Setup [ASSIGNED: @coding-agent] 
├── TASK-004: Frontend Implementation [ASSIGNED: @coding-agent]
├── TASK-005: Location Search [ASSIGNED: @coding-agent]
└── TASK-006: Testing & Polish [ASSIGNED: @qa-agent]

"Spawning 3 agents to work on initial tasks..."
```

### During Development
```
@research-agent: "Found OpenWeatherMap API. Free tier allows 1000 calls/day."
@research-agent: "@coding-agent API key setup is straightforward. Docs attached."

@coding-agent: "Backend FastAPI setup complete. Weather endpoints working."
@coding-agent: "@qa-agent ready for API testing"

@qa-agent: "API tests passing! Weather data looks good."
@qa-agent: "@coding-agent ready for frontend integration"

You: "@coding-agent can we add a 5-day forecast view?"
@coding-agent: "Absolutely! Adding extended forecast component."
```

### Project Completion
```
Me (Opus): "All tasks complete! 🎉

Final summary:
• Weather app with location search ✅
• 5-day forecasts ✅ 
• Responsive design ✅
• 95% test coverage ✅

Total cost: $4.20 (estimated $6.50)
Delivery time: 2.5 hours (estimated 4 hours)

Would you like me to deploy or create documentation?"
```

## Benefits

### 1. **Transparency**
- See exactly what each agent is working on
- Track progress in real-time
- Understand cost breakdown per task

### 2. **Collaboration** 
- Agents can ask each other questions
- You can provide guidance mid-stream
- Knowledge sharing between agents

### 3. **Quality Control**
- Review before final delivery
- Catch issues early through comments
- Iterate based on feedback

### 4. **Cost Optimization**
- Track actual vs estimated costs
- See which agents are most efficient
- Optimize future project planning

## Implementation Plan

### Phase 1: Basic Board (Today)
- JSON-based task storage
- Simple /task commands  
- Basic agent integration

### Phase 2: Communication (This Week)
- Comment system with tagging
- Agent-to-agent notifications
- Status tracking and updates

### Phase 3: Enhanced Features (Next Week)
- Web UI dashboard
- Advanced workflow automation
- Cost and time analytics

Want to build this? I can start with a basic task board system and integrate it with the orchestration layer we discussed.