# Agentic DevOps Lab
Python FastAPI service, deployed to AWS with Terraform.

## Rules
- Never commit to main. Use a feature branch and a PR.
- Every feature needs pytest tests. Run them before committing.
- Use a virtualenv in .venv.
- Never commit secrets, .tfstate or .pem files.
- Never run terraform apply or destroy without my approval.
- Keep PRs small, one purpose each.
- Create and edit files with the edit tool, not shell heredocs.
- Never add the "🤖 Generated with Claude Code" line to any PR.
