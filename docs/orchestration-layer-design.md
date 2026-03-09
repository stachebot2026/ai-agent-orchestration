# AI Orchestration Layer Design

## Vision
A smart dispatcher that automatically routes tasks to optimal agents based on complexity, cost, and capability.

## Architecture

### 1. **Task Classifier** (Sonnet)
```javascript
// Input: "Build a React app with user authentication"
// Output: Task breakdown + routing decisions

{
  "taskType": "software_project",
  "complexity": "medium", 
  "breakdown": [
    { "task": "architecture_design", "agent": "architect", "model": "opus" },
    { "task": "auth_research", "agent": "researcher", "model": "sonnet" },
    { "task": "backend_api", "agent": "coder", "model": "sonnet" },
    { "task": "frontend_components", "agent": "coder", "model": "sonnet" },
    { "task": "integration_testing", "agent": "qa", "model": "local" },
    { "task": "documentation", "agent": "docs", "model": "sonnet" }
  ],
  "estimatedCost": "$8.50",
  "estimatedTime": "4 hours"
}
```

### 2. **Agent Registry**
```json
{
  "agents": {
    "architect": {
      "models": ["opus", "sonnet"],
      "capabilities": ["system_design", "tech_decisions", "code_review"],
      "costPerTask": { "opus": "$3.00", "sonnet": "$0.50" },
      "qualityScore": 0.95
    },
    "coder": {
      "models": ["sonnet", "qwen"],
      "capabilities": ["implementation", "refactoring", "debugging"],
      "costPerTask": { "sonnet": "$0.40", "qwen": "$0.00" },
      "qualityScore": 0.85
    },
    "researcher": {
      "models": ["sonnet", "qwen"],
      "capabilities": ["web_search", "documentation", "api_exploration"],
      "costPerTask": { "sonnet": "$0.30", "qwen": "$0.00" },
      "qualityScore": 0.80
    },
    "qa": {
      "models": ["qwen", "sonnet"],
      "capabilities": ["testing", "validation", "bug_detection"],
      "costPerTask": { "qwen": "$0.00", "sonnet": "$0.20" },
      "qualityScore": 0.75
    }
  }
}
```

### 3. **Orchestration Engine**

**Core Logic:**
```python
class TaskOrchestrator:
    def __init__(self):
        self.agents = load_agent_registry()
        self.classifier = TaskClassifier()
        self.cost_optimizer = CostOptimizer()
    
    async def execute_task(self, user_input: str) -> TaskResult:
        # 1. Classify and break down
        plan = self.classifier.analyze(user_input)
        
        # 2. Optimize routing (cost vs quality)
        optimized_plan = self.cost_optimizer.optimize(plan)
        
        # 3. Execute workflow
        return await self.execute_workflow(optimized_plan)
    
    async def execute_workflow(self, plan: TaskPlan) -> TaskResult:
        results = {}
        
        for task in plan.tasks:
            # Check dependencies
            if self.dependencies_ready(task, results):
                # Spawn appropriate agent
                agent_result = await self.spawn_agent(
                    task.agent, 
                    task.model, 
                    task.prompt,
                    context=results
                )
                results[task.id] = agent_result
        
        return self.combine_results(results)
```

### 4. **Smart Routing Rules**

**Task → Agent Mapping:**
```yaml
routing_rules:
  architecture_design: 
    agent: architect
    model: opus  # Always use best for critical decisions
    
  code_implementation:
    agent: coder
    model_selection:
      - if complexity > 0.8: sonnet
      - if complexity < 0.3: qwen
      - else: sonnet
      
  research_tasks:
    agent: researcher  
    model_selection:
      - if requires_reasoning: sonnet
      - else: qwen
      
  testing_validation:
    agent: qa
    model: qwen  # Usually sufficient for testing
    fallback_to: sonnet  # If qwen fails
    
  documentation:
    agent: docs
    model: qwen  # Good enough for most docs
```

### 5. **Cost Optimization Engine**

```python
class CostOptimizer:
    def optimize(self, plan: TaskPlan) -> TaskPlan:
        # Quality constraints
        critical_tasks = plan.get_critical_path()
        
        # Always use best models for critical tasks
        for task in critical_tasks:
            task.model = self.get_best_model_for_task(task)
        
        # Optimize non-critical tasks for cost
        for task in plan.get_non_critical():
            task.model = self.get_cheapest_adequate_model(task)
        
        # Batch similar tasks to same agent (context efficiency)
        return self.batch_optimize(plan)
```

## Implementation Plan

### Phase 1: Core Orchestrator (Week 1)
```bash
# Build the orchestration service
/spawn "Create a task classification system that can analyze user requests and break them into subtasks"

# Test with simple workflows
orchestrator.execute("Create a simple todo API")
```

### Phase 2: Agent Templates (Week 2)
```bash
# Create specialized agent configs
/agents/create architect --model=opus --skills=system_design
/agents/create coder --model=sonnet --skills=implementation  
/agents/create researcher --model=sonnet --skills=web_search
```

### Phase 3: Smart Routing (Week 3)
```python
# Add ML-based task classification
# Train on our usage patterns
# Auto-tune model selection based on results
```

## Example Workflows

### "Build a Trading Dashboard"
**Orchestrator decides:**
1. **Architecture** (Architect + Opus): Design system → $3.00
2. **API Research** (Researcher + Sonnet): "Research trading APIs" → $0.30  
3. **Backend** (Coder + Sonnet): "Build FastAPI backend" → $0.40
4. **Frontend** (Coder + Sonnet): "Build React dashboard" → $0.50
5. **Testing** (QA + Qwen): "Test integration" → Free
6. **Docs** (Docs + Qwen): "Write README" → Free

**Total: $4.20 vs $15+ manual**

### "Debug Complex Algorithm"  
**Orchestrator decides:**
- **Critical path** → Architect + Opus → $3.00
- **Implementation** → Coder + Sonnet → $0.40  
- **Testing** → QA + Qwen → Free

## Benefits

1. **Zero Cognitive Load** - Just describe what you want
2. **Optimal Cost/Quality** - Automatic model selection
3. **Parallel Execution** - Multiple agents work simultaneously  
4. **Learning System** - Gets smarter over time
5. **Consistent Patterns** - Standardized workflows

## Key Components to Build

1. **Task Classifier Service** (OpenClaw skill)
2. **Agent Registry & Templates** 
3. **Workflow Engine** (orchestrates sessions_spawn)
4. **Cost Monitoring Dashboard**
5. **Quality Feedback Loop**

**Want to start building this?** We could begin with the task classifier - a system that takes your request and automatically figures out what agents to spawn and how to coordinate them.