#!/bin/bash
# Auto-commit script for coder agent
cd /home/stachebot/.openclaw/workspace/projects/ai-agent-orchestration

# Check if there are changes
if [[ `git status --porcelain` ]]; then
    # Add all changes
    git add .
    
    # Create commit message with timestamp and task info
    TASK_ID="${1:-TASK-XXX}"
    TIMESTAMP=$(date '+%Y-%m-%d %H:%M')
    MESSAGE="${2:-Code progress update}"
    
    git commit -m "[$TASK_ID] $MESSAGE ($TIMESTAMP)"
    
    # Push to GitHub
    git push origin main
    
    echo "✅ Committed and pushed: [$TASK_ID] $MESSAGE"
else
    echo "📝 No changes to commit"
fi
