# VTU internship monitor

Sends a phone notification for new Free and Stipend internships.

1. Open this folder in VS Code, then Source Control > Publish to GitHub.
2. In the ntfy phone app, subscribe to a hard-to-guess topic name.
3. On GitHub: Settings > Secrets and variables > Actions > New repository secret.
   Name: NTFY_TOPIC, value: your topic name only.
4. Settings > Actions > General > Workflow permissions > Read and write > Save.
5. Actions tab > VTU internship monitor > Run workflow.

Run `git pull` before editing, because the monitor commits seen.json.
