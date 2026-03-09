#!/usr/bin/env python3
"""
GitHub Integration for AI Agent Projects
Automatically creates repos and enables coder agent to commit regularly
"""

import os
import json
import requests
from typing import Dict, Optional, List
from datetime import datetime

class GitHubIntegration:
    def __init__(self):
        self.token = self._load_github_token()
        self.base_url = "https://api.github.com"
        self.username = "stachebar2026"  # Based on email stachebar2026@gmail.com
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "OpenClaw-Agent-System"
        }
        
    def _load_github_token(self) -> Optional[str]:
        """Load GitHub token from credentials file"""
        token_path = "/home/stachebot/.openclaw/credentials/github"
        try:
            with open(token_path, 'r') as f:
                content = f.read().strip()
                
                # Handle environment variable format: GITHUB_ACCESS_TOKEN=actual_token
                if '=' in content:
                    token = content.split('=', 1)[1].strip()
                else:
                    token = content
                
                if token and token != "GITHUB_ACCESS_TOKEN" and not token.startswith('GITHUB_'):
                    return token
                else:
                    print(f"⚠️  No valid GitHub token in {token_path}")
                    return None
        except FileNotFoundError:
            print(f"⚠️  GitHub credentials file not found: {token_path}")
            return None
    
    def test_connection(self) -> bool:
        """Test GitHub API connection"""
        if not self.token:
            return False
            
        try:
            response = requests.get(f"{self.base_url}/user", headers=self.headers)
            if response.status_code == 200:
                user_data = response.json()
                print(f"✅ GitHub connected as: {user_data.get('login', 'Unknown')}")
                return True
            else:
                print(f"❌ GitHub connection failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ GitHub connection error: {e}")
            return False
    
    def create_repository(self, project_id: str, title: str, description: str = "", private: bool = False) -> Dict:
        """Create a new GitHub repository for a project"""
        if not self.token:
            return {"error": "No GitHub token available"}
        
        # Clean project_id for repo name (GitHub requirements)
        repo_name = project_id.lower().replace('_', '-')
        
        repo_data = {
            "name": repo_name,
            "description": f"{title} - {description}",
            "private": private,
            "auto_init": True,  # Create with README
            "gitignore_template": "Node",  # Default to Node.js gitignore
            "license_template": "mit"
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/user/repos",
                headers=self.headers,
                json=repo_data
            )
            
            if response.status_code == 201:
                repo_info = response.json()
                return {
                    "success": True,
                    "repo_name": repo_name,
                    "clone_url": repo_info["clone_url"], 
                    "html_url": repo_info["html_url"],
                    "ssh_url": repo_info["ssh_url"]
                }
            else:
                error_msg = response.json().get("message", "Unknown error")
                return {"error": f"Failed to create repo: {error_msg}"}
                
        except Exception as e:
            return {"error": f"Repository creation failed: {e}"}
    
    def setup_local_repo(self, project_id: str, repo_info: Dict) -> str:
        """Set up local git repository and connect to GitHub"""
        if not repo_info.get("success"):
            return f"❌ Cannot setup local repo: {repo_info.get('error', 'Unknown error')}"
        
        # Create project directory in workspace
        project_dir = f"/home/stachebot/.openclaw/workspace/projects/{project_id}"
        os.makedirs(project_dir, exist_ok=True)
        
        # Git commands to set up repo
        commands = [
            f"cd {project_dir}",
            "git init",
            f"git remote add origin {repo_info['clone_url']}",
            "git config user.email 'stachebar2026@gmail.com'",
            "git config user.name 'AI Agent Team'",
            "echo '# AI Agent Project' > README.md",
            "echo 'node_modules/' > .gitignore",
            "echo '.env' >> .gitignore",
            "echo '*.log' >> .gitignore",
            "git add .",
            "git commit -m 'Initial commit: AI agent project setup'",
            f"git branch -M main",
            "git pull origin main --allow-unrelated-histories",
            "git push -u origin main"
        ]
        
        setup_script = " && ".join(commands)
        return setup_script
    
    def create_commit_script(self, project_id: str) -> str:
        """Create a script for the coder agent to make commits"""
        project_dir = f"/home/stachebot/.openclaw/workspace/projects/{project_id}"
        
        commit_script = f"""#!/bin/bash
# Auto-commit script for coder agent
cd {project_dir}

# Check if there are changes
if [[ `git status --porcelain` ]]; then
    # Add all changes
    git add .
    
    # Create commit message with timestamp and task info
    TASK_ID="${{1:-TASK-XXX}}"
    TIMESTAMP=$(date '+%Y-%m-%d %H:%M')
    MESSAGE="${{2:-Code progress update}}"
    
    git commit -m "[$TASK_ID] $MESSAGE ($TIMESTAMP)"
    
    # Push to GitHub
    git push origin main
    
    echo "✅ Committed and pushed: [$TASK_ID] $MESSAGE"
else
    echo "📝 No changes to commit"
fi
"""
        
        script_path = f"{project_dir}/commit.sh"
        with open(script_path, 'w') as f:
            f.write(commit_script)
        
        os.chmod(script_path, 0o755)  # Make executable
        
        return script_path
    
    def generate_project_structure(self, project_id: str, project_type: str) -> List[str]:
        """Generate initial project structure based on type"""
        project_dir = f"/home/stachebot/.openclaw/workspace/projects/{project_id}"
        
        # Common structure for most web projects
        if "app" in project_type.lower() or "dashboard" in project_type.lower():
            structure = [
                "backend/",
                "backend/src/",
                "backend/package.json",
                "frontend/", 
                "frontend/src/",
                "frontend/package.json",
                "docs/",
                "tests/",
                ".github/workflows/"
            ]
        elif "api" in project_type.lower():
            structure = [
                "src/",
                "src/routes/",
                "src/models/",
                "src/middleware/",
                "tests/",
                "docs/",
                "package.json",
                ".github/workflows/"
            ]
        else:
            # Generic structure
            structure = [
                "src/",
                "tests/",
                "docs/",
                "package.json"
            ]
        
        # Create directories and placeholder files
        commands = []
        for item in structure:
            full_path = f"{project_dir}/{item}"
            if item.endswith('/'):
                commands.append(f"mkdir -p {full_path}")
                # Add .gitkeep to empty directories
                commands.append(f"touch {full_path}.gitkeep")
            else:
                commands.append(f"mkdir -p {os.path.dirname(full_path)}")
                if item.endswith('.json'):
                    # Create basic package.json
                    commands.append(f"echo '{{\"name\": \"{project_id}\", \"version\": \"1.0.0\"}}' > {full_path}")
                else:
                    commands.append(f"touch {full_path}")
        
        return commands

# Global GitHub integration instance
github = GitHubIntegration()

def create_github_repo_for_project(project_id: str, title: str, description: str, project_type: str) -> str:
    """Create GitHub repo and set up local development environment"""
    
    if not github.token:
        return """
❌ **GitHub Integration Unavailable**

To enable GitHub integration:
1. Get a GitHub Personal Access Token from https://github.com/settings/tokens
2. Grant permissions: `repo`, `workflow`, `write:packages`
3. Save token to: `/home/stachebot/.openclaw/credentials/github`
4. Replace 'GITHUB_ACCESS_TOKEN' with your actual token

Without this, projects will work locally but won't have GitHub integration.
"""
    
    # Test connection first
    if not github.test_connection():
        return "❌ GitHub connection failed. Check your token in credentials/github"
    
    # Create the repository
    result = github.create_repository(project_id, title, description)
    
    if result.get("success"):
        response = f"""
🎉 **GitHub Repository Created Successfully**

**Repository**: {result['repo_name']}
**URL**: {result['html_url']}
**Clone URL**: {result['clone_url']}

**Setting up local development environment...**
"""
        
        # Set up local repository
        setup_script = github.setup_local_repo(project_id, result)
        response += f"\n**Local Git Setup Commands:**\n```bash\n{setup_script}\n```\n"
        
        # Create project structure
        structure_commands = github.generate_project_structure(project_id, project_type)
        if structure_commands:
            response += f"\n**Project Structure Setup:**\n```bash\n{' && '.join(structure_commands)}\n```\n"
        
        # Create commit script for coder agent
        script_path = github.create_commit_script(project_id)
        response += f"\n**Coder Agent Commit Script**: {script_path}\n"
        
        response += f"""
**Next Steps for Coder Agent:**
1. Work in `/home/stachebot/.openclaw/workspace/projects/{project_id}/`
2. Commit regularly: `./commit.sh TASK-001 "Implemented user authentication"`
3. All code will be automatically pushed to GitHub

**GitHub Integration Ready!** 🚀
"""
        
        return response
    else:
        return f"❌ Failed to create repository: {result.get('error', 'Unknown error')}"

def update_coder_agent_with_git():
    """Update the coder agent behavior to include git commits"""
    
    git_instructions = """
### 🔄 **Git Workflow (NEW)**

**After implementing any feature:**
```bash
# Commit your work (replace TASK-XXX and description)
./commit.sh TASK-001 "Implemented user authentication endpoints"

# This automatically:
# - Adds all changes
# - Creates timestamped commit 
# - Pushes to GitHub
```

**Commit frequently:**
- After completing a function or component
- Before switching to a different feature
- When reaching any working state
- At the end of your 15-minute session

**Commit message format:**
- `[TASK-001] Added login API endpoint (2026-03-08 14:45)`
- `[TASK-003] Fixed database connection issue (2026-03-08 15:12)`
- `[TASK-002] Completed user dashboard UI (2026-03-08 15:55)`

**Working Directory:**
All code goes in `/home/stachebot/.openclaw/workspace/projects/{project_id}/`
"""
    
    # Read current coder behavior
    coder_path = "/home/stachebot/.openclaw/workspace/agents/coder.md"
    with open(coder_path, 'r') as f:
        content = f.read()
    
    # Add git instructions after the "Implementation Work" section
    if "Git Workflow" not in content:
        # Find the insertion point (after implementation section)
        insertion_point = content.find("### 4. Code Quality & Handoff")
        if insertion_point > -1:
            updated_content = content[:insertion_point] + git_instructions + "\n" + content[insertion_point:]
            
            with open(coder_path, 'w') as f:
                f.write(updated_content)
            
            return "✅ Updated coder agent with Git workflow instructions"
        else:
            return "⚠️ Could not find insertion point in coder.md"
    else:
        return "ℹ️ Coder agent already has Git workflow instructions"

if __name__ == "__main__":
    # Test GitHub integration
    print("Testing GitHub Integration...")
    
    if github.test_connection():
        print("✅ GitHub integration ready")
        
        # Test repo creation
        test_result = create_github_repo_for_project(
            "test-ai-project", 
            "Test AI Project",
            "Testing automated repo creation",
            "web app"
        )
        print(test_result)
    else:
        print("❌ GitHub integration not available")
        
    # Update coder agent
    update_result = update_coder_agent_with_git()
    print(update_result)