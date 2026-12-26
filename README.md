# DevPilot MCP Server

[![DevPilot CI](https://github.com/Ujwal-2222/DevPilot-MCP-Server/actions/workflows/ci.yml/badge.svg)](https://github.com/Ujwal-2222/DevPilot-MCP-Server/actions/workflows/ci.yml)

DevPilot gives AI assistants **12 tools** for exploring GitHub repositories, reviewing Python files and tracking tool performance. It runs locally as a Python FastMCP server over standard input and output (stdio).

Ask GitHub Copilot to assess a repository before you contribute, explain changes in recent commits or identify functions that deserve a closer review.

[Technical guide](docs/DevPilot-Technical-Guide.md) · [PDF edition](docs/DevPilot-Technical-Guide.pdf)

## Try it in Copilot

After [connecting DevPilot](#connect-to-vs-code), send this prompt in Agent mode.

> Use DevPilot's `generate_repository_report` for Ujwal-2222/DevPilot-MCP-Server. Explain the health score, summarize recent changes and recommend three improvements. Flag any unavailable sections.

### Example report

A December 2026 run against this repository returned the following results. These figures describe that snapshot and will change as the project evolves.

| Signal | Result |
| --- | --- |
| Repository health | 79/100 · B · Good |
| Language distribution by bytes | Python 99.43% · Dockerfile 0.57% |
| Points earned | Documentation 20 · Testing 20 · CI/CD 15 · Activity 20 · Contributors 4 |
| Areas with zero points | License · Contribution guidelines |
| Suggested actions | Choose a license, add a contribution guide and invite additional contributors |

The score reflects repository indicators. For example, finding a test directory does not establish how much code the tests cover. Check the test results and coverage report separately.

## Project gallery

December 2026 snapshots. The server and intelligence report panels include cropped screenshots. The other panels summarize recorded output and workflow details. The Docker example predates the twelfth tool.

[View CI runs](https://github.com/Ujwal-2222/DevPilot-MCP-Server/actions) · [Offline slideshow](docs/demo.html) (open the downloaded HTML locally with its screenshots folder).

![Connect DevPilot to VS Code](docs/screenshots/mcp-server.png)

<details>
<summary>View seven more project panels</summary>

![Explore microsoft/vscode](docs/screenshots/copilot-analysis.png)

![Review repository health](docs/screenshots/intelligence-report.png)

![Inspect a Python function](docs/screenshots/code-quality.png)

![Compare tool execution times](docs/screenshots/execution-analytics.png)

![Run DevPilot with Docker Compose](docs/screenshots/docker.png)

![Check changes with GitHub Actions](docs/screenshots/github-actions.png)

![Measure test coverage](docs/screenshots/test-coverage.png)

</details>

## Architecture

```mermaid
flowchart TD
    A["VS Code · GitHub Copilot"] <-->|"MCP over stdio"| B["FastMCP server"]
    B --> C["Registered tools"]
    C --> D["Repository services"]
    D --> E["Shared GitHub client"]
    E -->|"HTTPS"| F["GitHub REST API"]
    D --> G["Health scoring and Python AST analysis"]
    C -->|"Execution metadata"| H["Execution logger"]
    H -->|"SQLAlchemy and PyMySQL"| I[("MySQL")]
    C --> J["Analytics service"]
    J -->|"Aggregate queries"| I
```

The intelligence service combines repository data into a single report. Check `report_status` and `unavailable_sections` before interpreting empty results. A failed issue lookup, for example, cannot establish that a repository has no open issues.

The execution logger records tool names, repositories, status and timing in `tool_executions`. The analytics service uses those records to calculate success rates and compare execution times.

## Tool reference

| Tool | What it returns |
| --- | --- |
| `health_check` | DevPilot status and version |
| `get_repository_info` | Description, stars, forks, default branch and combined open issue and pull request count |
| `get_repository_structure` | Root files and directories |
| `get_repository_languages` | Language distribution by code bytes |
| `get_recent_commits` | Commit IDs, authors, messages and dates |
| `get_contributors` | Contributor rankings and contribution counts |
| `get_open_issues` | Open issues with pull requests filtered out |
| `get_pull_requests` | Branches, draft status, requested reviewers and merge details |
| `get_repository_health` | Weighted score, grade, breakdown and recommendations |
| `analyze_code_quality` | Python syntax and AST checks for function length, parameters, branching and missing docstrings |
| `generate_repository_report` | Consolidated repository metrics, activity and recommendations |
| `get_execution_analytics` | Tool usage, success rates and timing statistics from MySQL |

## Local setup

These commands use Windows PowerShell. The development environment used Python 3.14, MySQL 8.0 and VS Code. Start MySQL before testing database access.

### 1. Install the server

```powershell
git clone https://github.com/Ujwal-2222/DevPilot-MCP-Server.git
Set-Location DevPilot-MCP-Server
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 2. Configure GitHub and MySQL

Create a local MySQL database named `devpilot_db` and a dedicated account named `devpilot_user`. Give the account permission to create tables and indexes during setup and to read and write execution records in that database.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
code .env
```

In the **editor**, configure the following keys. Replace the blank values with your own credentials. Use a fine-grained GitHub token with read access to the repositories you intend to analyze.

```dotenv
GITHUB_TOKEN=
DB_HOST=localhost
DB_PORT=3306
DB_NAME=devpilot_db
DB_USER=devpilot_user
DB_PASSWORD=
```

Keep credentials out of Git, screenshots and chat messages. Restart the server after changing credentials.

### 3. Initialize and verify

Run these commands from the repository root.

```powershell
.\.venv\Scripts\python.exe -m app.database
.\.venv\Scripts\python.exe -c "from app.database import engine, Base; from app.models import ToolExecution; Base.metadata.create_all(engine)"
.\.venv\Scripts\python.exe -c "import asyncio; from app.server import mcp; print([t.name for t in asyncio.run(mcp.list_tools())])"
```

The database check should identify `devpilot_db`. The last command should list 12 tools.

## Connect to VS Code

Open the repository root in VS Code and sign in to GitHub Copilot. Add the following server to the workspace-root `.mcp.json`. Replace the example path with the absolute path returned by `(Resolve-Path .\.venv\Scripts\python.exe).Path`. Use forward slashes or escaped backslashes in JSON. If the file already exists, merge the DevPilot entry into `mcpServers`.

```json
{
  "mcpServers": {
    "devpilot": {
      "type": "stdio",
      "command": "C:/path/to/DevPilot-MCP-Server/.venv/Scripts/python.exe",
      "args": ["-m", "app.server"],
      "tools": ["*"]
    }
  }
}
```

1. Keep the machine-specific configuration local. Run `git check-ignore .mcp.json` and confirm it prints the filename.
2. Open Copilot Chat, select an available model and send a greeting to initialize the session.
3. Run **MCP: List Servers** from the Command Palette. Select **devpilot** and start it if needed.
4. Ask Copilot to run `health_check`. Expand the tool call to verify which server answered.
5. Ask Copilot to run `get_repository_info` for `microsoft/vscode`. This second check verifies access to GitHub.

## Tests and coverage

Install the development dependencies and run the automated tests.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest --cov=app.services.github_client --cov=app.utils.code_analyzer --cov=app.utils.health_scorer --cov-report=term-missing
```

The recorded unit test run passed **40 tests**. The coverage run measured **94% across the three modules named above**. For a separate MCP integration check with live GitHub and MySQL access, run the client below. It can consume GitHub API quota and add execution records.

```powershell
.\.venv\Scripts\python.exe -m tests.test_client
```

## Docker build check

With Docker Desktop running, build the application image and verify its runtime imports. This check requires no database credentials.

```powershell
docker build -t devpilot-mcp:1.0 .
docker run --rm devpilot-mcp:1.0 python -c "import mcp, sqlalchemy, pymysql, httpx; print('Imports OK')"
```

The [Compose configuration](compose.yaml) defines the application and a separate MySQL service. The container database has its own persistent volume. Local MySQL records are separate from the container records.

## Troubleshooting

| Symptom | First check |
| --- | --- |
| Server cannot start before the session runtime exists | Send a message in Copilot Chat, then start DevPilot again. |
| Server appears stopped or exits immediately | Open the DevPilot output channel. Check the interpreter path and run `.\.venv\Scripts\python.exe -m app.server` from the project root. A quiet process waiting for stdio is expected. Press Ctrl+C to exit. |
| Health check succeeds but GitHub returns 401 | Verify the token in the local environment and restart DevPilot after replacing it. |
| MySQL reports access denied | Check the account, host and password with `.\.venv\Scripts\python.exe -m app.database`. |
