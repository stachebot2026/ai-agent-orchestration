# Main Agent as Orchestrator

## Vision
Transform this chat into an intelligent orchestration hub where every request is automatically analyzed and optimally routed.

## How It Works

**You**: "Build a weather app"
**Me (Main Agent)**: 
1. *Analyzes request* → Complex software project
2. *Decides delegation* → Architecture (me+Opus) + Implementation (sub-agents+Sonnet)  
3. *Auto-spawns* → 3 specialized agents
4. *Coordinates* → Manages dependencies and integration
5. *Delivers* → Complete solution with summary

## Implementation Strategy

### 1. **Request Analysis Pattern** 
Add this logic to every response:

```
BEFORE responding, I automatically ask:
- Complexity: Simple query or complex project?
- Skills needed: Coding, research, analysis, etc.
- Optimal routing: Do myself vs delegate vs hybrid?
- Cost optimization: Which models for which parts?
```

### 2. **Delegation Decision Matrix**

```yaml
# Built into my reasoning process

immediate_response:  # Handle directly
  - Questions about existing systems
  - Simple explanations  
  - Status checks
  - Quick troubleshooting

spawn_coder: # sessions_spawn with coding agent  
  - "Build/create/implement X"
  - "Write code for Y" 
  - "Fix bug in Z"
  - Model: Sonnet (cost-efficient)

spawn_researcher: # sessions_spawn with research agent
  - "Research best practices for X"
  - "Find documentation for Y"
  - "Compare technologies A vs B"
  - Model: Sonnet 

spawn_analyst: # sessions_spawn with analysis agent
  - "Analyze this data" 
  - "Review this code"
  - "Optimize performance"
  - Model: Sonnet or Opus based on complexity

hybrid_approach: # I coordinate multiple agents
  - Complex software projects
  - Multi-step workflows
  - Integration tasks
```

### 3. **Built-in Agent Templates**

Create reusable agent profiles I can quickly spawn:

```json
{
  "coder": {
    "model": "anthropic/claude-sonnet-4-20250514",
    "systemPrompt": "You are a focused coding agent. Build clean, working code with good practices. Always include tests and documentation.",
    "cleanup": "keep",
    "timeoutMinutes": 30
  },
  
  "researcher": {
    "model": "anthropic/claude-sonnet-4-20250514", 
    "systemPrompt": "You are a research specialist. Find accurate, current information. Summarize key findings clearly.",
    "cleanup": "delete",
    "timeoutMinutes": 15
  },
  
  "analyst": {
    "model": "anthropic/claude-sonnet-4-20250514",
    "systemPrompt": "You are a technical analyst. Provide thorough analysis with actionable recommendations.",
    "cleanup": "keep", 
    "timeoutMinutes": 20
  }
}
```

### 4. **Automatic Workflow Coordination**

For complex requests, I become the project manager:

```
Example: "Build a trading dashboard"

My process:
1. "I'll coordinate this project across specialized agents"
2. Spawn architect: "Design dashboard architecture" 
3. Spawn researcher: "Research trading APIs and charting libraries"
4. Wait for results, then spawn coder: "Implement based on architecture + research"
5. Spawn tester: "Validate the implementation" 
6. Integrate results and present final solution
```

## What This Requires

### 1. **Enhanced Decision Logic** 
I need to automatically evaluate every request and make routing decisions:

```python
def analyze_request(user_input):
    if is_simple_question(user_input):
        return "handle_directly"
    elif is_coding_task(user_input):
        return "spawn_coder" 
    elif is_complex_project(user_input):
        return "orchestrate_workflow"
```

### 2. **Agent Profile Library**
Pre-defined agent configs stored in workspace:
- `/workspace/agents/coder.json`
- `/workspace/agents/researcher.json`  
- `/workspace/agents/analyst.json`

### 3. **Cost Awareness**
Built-in cost optimization in my decision making:
- Use Opus only for critical architecture decisions (me)
- Default to Sonnet for most sub-agent work
- Track and report token usage per project

### 4. **Result Integration** 
Smart coordination of multiple agent outputs:
- Combine research + implementation results
- Handle dependencies (research before coding)
- Present unified final deliverables

## Implementation Plan

### Phase 1: Smart Delegation (Today)
- Add request analysis to my response pattern
- Create basic agent templates 
- Start with simple spawn decisions

### Phase 2: Workflow Coordination (This Week)
- Add complex project orchestration
- Build dependency management
- Create result integration patterns

### Phase 3: Optimization (Next Week)  
- Add cost tracking and reporting
- Fine-tune delegation decisions based on results
- Add quality feedback loops

## Example Interactions

**Before** (manual):
```
You: "Build a React app"
Me: "I'll help you build that. Let me start with..."
*Uses Opus for everything*
```

**After** (orchestrated):
```  
You: "Build a React app"
Me: "I'll orchestrate this project:
     • Spawning architecture agent (Sonnet) for design
     • Spawning coding agent (Sonnet) for implementation  
     • Spawning QA agent (local) for testing
     Estimated cost: $1.20 vs $8+ manual
     Working..."
     
*3 agents work in parallel*

Me: "Complete! Here's your React app with authentication, 
     tests, and deployment guide. Total cost: $0.95"
```

## Getting Started

1. **Switch this session to Sonnet** for cost efficiency
2. **Create agent templates** in workspace
3. **Add orchestration logic** to my response pattern
4. **Test with simple delegation** tasks

Want me to start implementing this transformation right now?