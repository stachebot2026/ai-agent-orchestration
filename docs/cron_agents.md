# Cron-Based Agent Scheduling System

## Overview
Token-efficient agent system where specialists work in scheduled 15-minute windows instead of being constantly active.

## Schedule (Hourly Staggered)

### 🏗️ **Architect Agent** 
- **Time**: `:00` (top of every hour)
- **Duration**: 15 minutes max
- **Focus**: High-level design, architecture decisions, code reviews

### 🔍 **Research Agent**
- **Time**: `:20` (20 minutes past hour)  
- **Duration**: 15 minutes max
- **Focus**: Documentation, API research, best practices

### 👨‍💻 **Coding Agent**
- **Time**: `:40` (40 minutes past hour)
- **Duration**: 15 minutes max  
- **Focus**: Implementation, building what was designed

### 🧪 **QA Agent**
- **Time**: `:55` (55 minutes past hour)
- **Duration**: 15 minutes max
- **Focus**: Testing what was just built, validation

## Agent Wake-Up Protocol

Every agent follows the same pattern when they wake up:

### 1. **Context Loading** (1-2 minutes)
```bash
# Load recent memory and project state
- Read /workspace/memory/YYYY-MM-DD.md (today)
- Check active projects: /project list
- Review tasks assigned to me
```

### 2. **Task Assessment** (2-3 minutes)  
```bash
# Find work to do
- Check tasks with status=todo and assignee=me
- Check comments where I was @mentioned since last run
- Prioritize by: urgent > high > medium > low
- Estimate what can be completed in remaining time
```

### 3. **Work Execution** (8-10 minutes)
```bash
# Do the actual work
- Update task status: /task update TASK-XXX --status in_progress
- Complete the assigned work (code, research, testing, etc.)
- Document progress: /task comment TASK-XXX "Progress update..."
- Collaborate: /task comment TASK-XXX "@agent-name question"
```

### 4. **Status Update & Handoff** (2-3 minutes)
```bash
# Wrap up and communicate
- Update task status: done/blocked/in_progress
- Summarize what was accomplished  
- Tag next agents if needed: "@coding-agent ready for implementation"
- Log completion: /task comment TASK-XXX "Work session complete. Next: [...]"
```

## Benefits

### 💰 **Token Efficiency**
- **Before**: Agents always active → continuous token burn
- **After**: 15 min/hour per agent → ~75% token savings
- **Total**: 1 hour of agent work per 4-hour cycle instead of continuous

### ⏰ **Predictable Scheduling** 
- You know when agents will work on your projects
- Can plan around agent activity windows
- No resource conflicts between agents

### 🔄 **Natural Collaboration Flow**
- Architect designs → Research gathers info → Coder implements → QA tests
- Each agent hands off cleanly to the next
- Comments provide async communication

## Implementation

### Cron Job Creation
```bash
# Architect Agent - Every hour at :00
0 * * * * openclaw cron add --schedule="0 * * * *" --agent=architect --duration=15min

# Research Agent - Every hour at :20  
20 * * * * openclaw cron add --schedule="20 * * * *" --agent=researcher --duration=15min

# Coding Agent - Every hour at :40
40 * * * * openclaw cron add --schedule="40 * * * *" --agent=coder --duration=15min

# QA Agent - Every hour at :55
55 * * * * openclaw cron add --schedule="55 * * * *" --agent=qa --duration=15min
```

### Agent Templates (Updated)
Each agent gets a standardized wake-up script that:
1. Loads context efficiently  
2. Finds relevant work
3. Works for max 15 minutes
4. Updates status and hands off

## Example Hour Cycle

### 2:00 PM - Architect Agent Wakes
```
[2:00] Loading context... found 3 active projects
[2:02] Checking tasks... TASK-001 needs architecture review
[2:03] Starting architecture design for trading-app...
[2:12] Architecture complete! React + FastAPI + Redis
[2:14] @research-agent need docs for Redis integration
[2:15] Sleeping until 3:00...
```

### 2:20 PM - Research Agent Wakes  
```
[2:20] Loading context... architect mentioned me
[2:22] Researching Redis integration docs...
[2:28] Found great tutorials and best practices
[2:30] @coding-agent Redis setup docs attached to TASK-003
[2:35] Sleeping until 3:20...
```

### 2:40 PM - Coding Agent Wakes
```
[2:40] Loading context... Redis docs ready, can start TASK-003
[2:42] Implementing Redis integration...
[2:52] Backend Redis layer complete, tests passing
[2:54] @qa-agent ready for Redis integration testing
[2:55] Sleeping until 3:40...
```

### 2:55 PM - QA Agent Wakes
```
[2:55] Loading context... new Redis integration to test
[2:57] Running Redis integration tests...
[3:05] All tests passing! Integration looks solid
[3:07] TASK-003 marked complete, no issues found
[3:10] Sleeping until 3:55...
```

This creates a natural production line where each agent builds on the previous agent's work during their scheduled window.